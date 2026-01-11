-- Initialize database schema for rating model system

-- Model versions table
CREATE TABLE IF NOT EXISTS model_versions (
    id SERIAL PRIMARY KEY,
    version VARCHAR(50) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active',
    deployment_percentage FLOAT DEFAULT 0.0,
    accuracy FLOAT,
    precision_score FLOAT,
    recall FLOAT,
    f1_score FLOAT,
    metadata JSONB,
    weights JSONB
);

-- Predictions table
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    model_version VARCHAR(50) NOT NULL,
    client_id VARCHAR(100),
    predicted_rating VARCHAR(10),
    predicted_score FLOAT,
    confidence FLOAT,
    features JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (model_version) REFERENCES model_versions(version)
);

-- A/B tests table
CREATE TABLE IF NOT EXISTS ab_tests (
    id SERIAL PRIMARY KEY,
    test_name VARCHAR(100) UNIQUE NOT NULL,
    model_a VARCHAR(50) NOT NULL,
    model_b VARCHAR(50) NOT NULL,
    traffic_split FLOAT DEFAULT 0.5,
    status VARCHAR(20) DEFAULT 'running',
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    winner VARCHAR(50),
    metadata JSONB,
    FOREIGN KEY (model_a) REFERENCES model_versions(version),
    FOREIGN KEY (model_b) REFERENCES model_versions(version)
);

-- A/B test results table
CREATE TABLE IF NOT EXISTS ab_test_results (
    id SERIAL PRIMARY KEY,
    test_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    client_id VARCHAR(100),
    predicted_rating VARCHAR(10),
    actual_rating VARCHAR(10),
    is_correct BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (test_name) REFERENCES ab_tests(test_name),
    FOREIGN KEY (model_version) REFERENCES model_versions(version)
);

-- Backtest results table
CREATE TABLE IF NOT EXISTS backtest_results (
    id SERIAL PRIMARY KEY,
    model_version VARCHAR(50) NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    accuracy FLOAT,
    precision_score FLOAT,
    recall FLOAT,
    f1_score FLOAT,
    num_predictions INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB,
    FOREIGN KEY (model_version) REFERENCES model_versions(version)
);

-- Optimization runs table
CREATE TABLE IF NOT EXISTS optimization_runs (
    id SERIAL PRIMARY KEY,
    run_id VARCHAR(100) UNIQUE NOT NULL,
    algorithm VARCHAR(50) NOT NULL,
    config JSONB,
    best_weights JSONB,
    best_score FLOAT,
    iterations INTEGER,
    duration_seconds FLOAT,
    status VARCHAR(20) DEFAULT 'running',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- Model performance metrics table
CREATE TABLE IF NOT EXISTS performance_metrics (
    id SERIAL PRIMARY KEY,
    model_version VARCHAR(50) NOT NULL,
    metric_name VARCHAR(50) NOT NULL,
    metric_value FLOAT NOT NULL,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (model_version) REFERENCES model_versions(version)
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_predictions_model_version ON predictions(model_version);
CREATE INDEX IF NOT EXISTS idx_predictions_created_at ON predictions(created_at);
CREATE INDEX IF NOT EXISTS idx_ab_test_results_test_name ON ab_test_results(test_name);
CREATE INDEX IF NOT EXISTS idx_ab_test_results_created_at ON ab_test_results(created_at);
CREATE INDEX IF NOT EXISTS idx_backtest_results_model_version ON backtest_results(model_version);
CREATE INDEX IF NOT EXISTS idx_performance_metrics_model_version ON performance_metrics(model_version);
CREATE INDEX IF NOT EXISTS idx_performance_metrics_recorded_at ON performance_metrics(recorded_at);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for model_versions
CREATE TRIGGER update_model_versions_updated_at BEFORE UPDATE ON model_versions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default model version
INSERT INTO model_versions (version, status, deployment_percentage, metadata)
VALUES ('v1.0.0', 'active', 100.0, '{"description": "Initial baseline model"}')
ON CONFLICT (version) DO NOTHING;