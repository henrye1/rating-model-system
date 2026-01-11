# register_baseline_model.py

from datetime import datetime
from production_system import ModelVersion, ModelRegistry, GlobalWeights, get_baseline_cpg_weights

# Initialize the registry (same path as in your config)
registry = ModelRegistry("output/model_registry")

# Define baseline weights
baseline_weights = {
    'global': GlobalWeights(),
    'cpg': get_baseline_cpg_weights()
}

# Create a model version
model_version = ModelVersion(
    version_id="baseline_v1",
    created_at=datetime.now(),
    algorithm="baseline",
    config={},
    weights=baseline_weights,
    performance={"valid_mae": 0.5},
    status="active",
    deployment_percentage=100.0
)

# Register and save the model
registry.register_model(model_version)
print("✅ Baseline model 'baseline_v1' registered and deployed successfully.")