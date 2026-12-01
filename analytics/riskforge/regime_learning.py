import numpy as np
from collections.abc import Sequence
from .regime_explanations import explain_regime
from .regime_models import RegimeFeatures
from .regime_models import RegimeResult
class LearnedRegimeModel:
    def __init__(
        self,
        cluster_count: int=3,
        iteration_count: int=50
    ):
        if cluster_count!=3:
            raise ValueError(
                "cluster_count must be 3"
            )
        if iteration_count<1:
            raise ValueError(
                "iteration_count must be positive"
            )
        self._cluster_count=cluster_count
        self._iteration_count=iteration_count
        self._mean=None
        self._scale=None
        self._centroids=None
        self._labels=None
    @staticmethod
    def _matrix(
        features: Sequence[RegimeFeatures]
    ):
        return np.asarray(
            [
                [
                    item.annualized_return,
                    item.annualized_volatility,
                    item.maximum_drawdown,
                    item.momentum
                ]
                for item in features
            ],
            dtype=float
        )
    @staticmethod
    def _stress_score(row: np.ndarray)->float:
        return float(
            row[1]+max(0.0, -row[2])+max(0.0, -row[3])
        )
    def fit(
        self,
        features: Sequence[RegimeFeatures]
    )->"LearnedRegimeModel":
        if len(features)<self._cluster_count:
            raise ValueError(
                "at least three feature windows are required"
            )
        matrix=self._matrix(features)
        self._mean=np.mean(
            matrix,
            axis=0
        )
        self._scale=np.std(
            matrix,
            axis=0
        )
        self._scale=np.where(
            self._scale==0.0,
            1.0,
            self._scale
        )
        normalized=(matrix-self._mean)/self._scale
        order=np.argsort(
            [
                self._stress_score(row)
                for row in matrix
            ]
        )
        seed_indices=[
            order[0],
            order[len(order)//2],
            order[-1]
        ]
        centroids=normalized[
            seed_indices
        ].copy()
        for _ in range(self._iteration_count):
            distances=np.linalg.norm(
                normalized[:, None, :]-centroids[None, :, :],
                axis=2
            )
            assignments=np.argmin(
                distances,
                axis=1
            )
            updated=centroids.copy()
            for cluster in range(
                self._cluster_count
            ):
                members=normalized[
                    assignments==cluster
                ]
                if members.size:
                    updated[cluster]=np.mean(
                        members,
                        axis=0
                    )
            if np.allclose(
                centroids,
                updated
            ):
                break
            centroids=updated
        self._centroids=centroids
        centroid_stress=[
            self._stress_score(
                centroid*self._scale+self._mean
            )
            for centroid in centroids
        ]
        ranked=np.argsort(
            centroid_stress
        )
        self._labels={
            int(ranked[0]): "calm",
            int(ranked[1]): "normal",
            int(ranked[2]): "stressed"
        }
        return self
    def predict(
        self,
        features: RegimeFeatures
    )->RegimeResult:
        if self._centroids is None:
            raise RuntimeError(
                "model must be fitted before prediction"
            )
        row=self._matrix(
            [features]
        )
        normalized=(row-self._mean)/self._scale
        distances=np.linalg.norm(
            normalized[:, None, :]-self._centroids[None, :, :],
            axis=2
        )[0]
        cluster=int(
            np.argmin(distances)
        )
        nearest=float(
            distances[cluster]
        )
        confidence=float(
            np.clip(
                1.0/(1.0+nearest),
                0.50,
                0.99
            )
        )
        regime=self._labels[cluster]
        return RegimeResult(
            regime=regime,
            confidence=confidence,
            features=features,
            drivers=explain_regime(
                regime,
                features
            )
        )