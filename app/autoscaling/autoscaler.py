## 📄 app/autoscaling/autoscaler.py
from __future__ import annotations
from app.autoscaling.worker_metrics import WorkerPoolMetrics
from app.autoscaling.scaling_policy import ScalingPolicy, ScalingDecision


class AutoScaler:
    def decide(self, metrics: WorkerPoolMetrics, policy: ScalingPolicy) -> ScalingDecision:
        target = metrics.active_workers

        if metrics.pending_queue_depth >= policy.scale_up_queue_threshold:
            target = min(metrics.active_workers + 1, policy.max_workers)
            action = "scale_up"
        elif metrics.pending_queue_depth <= policy.scale_down_queue_threshold:
            target = max(metrics.active_workers - 1, policy.min_workers)
            action = "scale_down"
        else:
            action = "no_change"

        return ScalingDecision(target_worker_count=target, action=action)
