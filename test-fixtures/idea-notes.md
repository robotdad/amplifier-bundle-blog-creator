# Idea: Kubernetes Autoscaling in Production

Random thoughts about our recent migration to K8s autoscaling:

## The Problem
- Manual scaling was killing us
- Had to wake up at 2am to scale up for traffic spikes
- Over-provisioning wasting money
- Under-provisioning causing outages

## What We Tried
- Horizontal Pod Autoscaler (HPA) based on CPU
- Worked okay but not great
- CPU doesn't tell the full story
- Latency is what users care about

## The Breakthrough
- Custom metrics from Prometheus
- Scale based on request queue depth
- Scale based on p95 latency
- Much better signal than raw CPU

## Key Lessons
- Start conservative with scale-up/scale-down policies
- Don't thrash (rapid scale up/down is worse than slow)
- Set reasonable min/max bounds
- Monitor your monitoring (meta but important)

## The Results
- 40% cost reduction (fewer idle pods)
- 99.9% uptime during traffic spikes
- Sleep through the night again
- Team is happy

## Things to Cover
- How HPA works under the hood
- Why CPU metrics lie
- Custom metrics setup with Prometheus adapter
- Real production configuration examples
- Common gotchas and how to avoid them
