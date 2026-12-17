"""Model selection, fitting, and evaluation utilities."""

from __future__ import annotations

from dataclasses import dataclass

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline

from .config import ModelingConfig
from .features import MODEL_FEATURE_COLUMNS, TARGET_COLUMN


@dataclass
class TrainedModelArtifacts:
    model_name: str
    pipeline: Pipeline
    metrics: dict
    feature_importance: pd.DataFrame
    feature_columns: list[str]


def _candidate_models(config: ModelingConfig) -> dict[str, object]:
    """Build the candidate regressors listed in the YAML configuration."""
    catalog = {
        "random_forest": RandomForestRegressor(
            n_estimators=500,
            min_samples_leaf=2,
            random_state=config.random_seed,
            n_jobs=-1,
        ),
        "gradient_boosting": GradientBoostingRegressor(
            random_state=config.random_seed,
            learning_rate=0.03,
            n_estimators=300,
            max_depth=3,
            subsample=0.90,
        ),
    }
    return {name: catalog[name] for name in config.candidate_models}


def _build_pipeline(model: object) -> Pipeline:
    """Wrap each estimator with median imputation for missing numeric fields."""
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("model", model),
        ]
    )


def train_priority_model(modeling_frame: pd.DataFrame, config: ModelingConfig) -> TrainedModelArtifacts:
    """Train multiple regressors, select the best one, and return its artifacts."""
    feature_columns = [
        column
        for column in MODEL_FEATURE_COLUMNS
        if column in modeling_frame.columns
    ]

    X = modeling_frame[feature_columns]
    y = modeling_frame[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=config.test_size,
        random_state=config.random_seed,
    )

    folds = min(config.cv_folds, max(2, len(X_train) // 20))
    kfold = KFold(n_splits=folds, shuffle=True, random_state=config.random_seed)

    best_artifacts: TrainedModelArtifacts | None = None
    evaluation_log: dict[str, dict[str, float]] = {}

    for model_name, estimator in _candidate_models(config).items():
        pipeline = _build_pipeline(estimator)

        scoring = {
            "mae": "neg_mean_absolute_error",
            "r2": "r2",
        }
        cv_results = cross_validate(
            pipeline,
            X_train,
            y_train,
            cv=kfold,
            scoring=scoring,
            return_train_score=False,
        )

        pipeline.fit(X_train, y_train)
        predictions = pipeline.predict(X_test)

        metrics = {
            "cv_mae_mean": float(-cv_results["test_mae"].mean()),
            "cv_mae_std": float(cv_results["test_mae"].std()),
            "cv_r2_mean": float(cv_results["test_r2"].mean()),
            "test_mae": float(mean_absolute_error(y_test, predictions)),
            "test_rmse": float(np.sqrt(mean_squared_error(y_test, predictions))),
            "test_r2": float(r2_score(y_test, predictions)),
        }
        evaluation_log[model_name] = metrics.copy()

        trained_model = pipeline.named_steps["model"]
        if hasattr(trained_model, "feature_importances_"):
            feature_importance = pd.DataFrame(
                {
                    "feature": feature_columns,
                    "importance": trained_model.feature_importances_,
                }
            ).sort_values("importance", ascending=False, ignore_index=True)
        else:
            feature_importance = pd.DataFrame(
                {"feature": feature_columns, "importance": np.nan}
            )

        candidate_artifacts = TrainedModelArtifacts(
            model_name=model_name,
            pipeline=pipeline,
            metrics=metrics.copy(),
            feature_importance=feature_importance,
            feature_columns=feature_columns,
        )

        if best_artifacts is None or metrics["test_mae"] < best_artifacts.metrics["test_mae"]:
            best_artifacts = candidate_artifacts

    if best_artifacts is None:
        raise RuntimeError("No machine-learning models were trained.")

    best_artifacts.metrics = {
        **best_artifacts.metrics,
        "candidate_evaluations": evaluation_log,
    }
    return best_artifacts


def persist_model(model_artifacts: TrainedModelArtifacts, output_path: str) -> None:
    """Store the best sklearn pipeline on disk so future runs can reuse it."""
    joblib.dump(model_artifacts.pipeline, output_path)
