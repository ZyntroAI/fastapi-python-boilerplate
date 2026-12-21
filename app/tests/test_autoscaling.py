from app.autoscaling.worker_metrics import WorkerPoolMetrics
from app.autoscaling.scaling_policy import ScalingPolicy
from app.autoscaling.autoscaler import AutoScaler


def test_scale_up_when_queue_is_deep():
    metrics = WorkerPoolMetrics(
        pending_queue_depth=45,
        active_workers=2,
        cpu_utilization_pct=78.0,
        memory_utilization_pct=62.0,
        high_priority_pending=12,
    )
    policy = ScalingPolicy(
        min_workers=1,
        max_workers=8,
        scale_up_queue_threshold=30,
        scale_down_queue_threshold=5,
    )
    autoscaler = AutoScaler()
    decision = autoscaler.decide(metrics, policy)
    assert decision.action == "scale_up"
    assert decision.target_worker_count == 3


def test_scale_down_when_queue_is_light():
    metrics = WorkerPoolMetrics(
        pending_queue_depth=3,
        active_workers=4,
        cpu_utilization_pct=12.0,
        memory_utilization_pct=18.0,
        high_priority_pending=0,
    )
    policy = ScalingPolicy(1, 8, 30, 5)
    autoscaler = AutoScaler()
    decision = autoscaler.decide(metrics, policy)
    assert decision.action == "scale_down"
    assert decision.target_worker_count == 3
