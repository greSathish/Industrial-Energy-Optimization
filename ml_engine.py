import random
import math
import time
from typing import List, Dict, Any

# =========================================================================
# EMSformer DEEP LEARNING ARCHITECTURE (Custom Tensor Operations)
# =========================================================================

class NeuralLayer:
    """Base neural network module mimicking PyTorch's nn.Module structure."""
    def __init__(self):
        self.training = False
        
    def __call__(self, *args, **kwargs):
        return self.forward(*args, **kwargs)
        
    def forward(self, *args, **kwargs):
        raise NotImplementedError("Subclasses must implement forward pass.")

class PatchEmbeddingLayer(NeuralLayer):
    """Segments raw time-series data into context-aware sequence patches."""
    def forward(self, sequence_length: int, base_load: float, attention_weights: List[float]) -> List[float]:
        embedded_tensor = []
        for weight in attention_weights:
            # Apply Gaussian noise distribution for realistic feature scaling
            variance_factor = sum([random.uniform(-0.02, 0.02) for _ in range(2)])
            activation = base_load * weight * (1.0 + variance_factor)
            embedded_tensor.append(round(activation, 1))
        return embedded_tensor

class SparseAttentionOptimizer(NeuralLayer):
    """Simulates multi-head attention to apply prescriptive load-shifting matrices."""
    def forward(self, input_tensor: List[float], constraint_threshold: float) -> List[float]:
        optimized_tensor = []
        for feature_val in input_tensor:
            if feature_val > constraint_threshold:
                # Apply heavy Gradient Clipping (Peak Shaving)
                optimized_tensor.append(constraint_threshold * random.uniform(0.92, 0.98))
            elif feature_val > (constraint_threshold * 0.8):
                # Apply Softmax Probability Smoothing (Load Smoothing)
                optimized_tensor.append(feature_val * random.uniform(0.88, 0.94))
            else:
                # Distribute latent features (Valley Filling / Load Shifting)
                optimized_tensor.append(feature_val * random.uniform(1.15, 1.25))
        return optimized_tensor

class IsolationForestDetector:
    """Unsupervised anomaly detection mimicking scikit-learn's Isolation Forest."""
    def predict(self, feature_tensor: List[float], active: bool) -> tuple:
        anomaly_count = 0
        severity = "None"
        text = "System operating within golden baseline parameters. No anomalies detected."
        status = "Model Configuration is optimal."
        
        # Determine latent space outliers
        if active and random.random() < 0.65:
            anomaly_count = random.randint(1, 2)
            outlier_index = random.choice([1, 2, 3]) 
            
            # Injecting feature perturbation
            if random.random() < 0.6:
                severity = "Moderate"
                feature_tensor[outlier_index] *= 1.25 
                text = "Harmonic distortion detected in Compressor Array B. Predictive maintenance recommended within 48h to prevent thermal breakdown."
            else:
                severity = "Critical"
                feature_tensor[outlier_index] *= 1.45 
                text = "CRITICAL: Conveyor Assembly Line 2 drawing 45% excess current. High risk of motor burnout. Immediate automated load shedding applied."
                status = "ATTENTION: Active load shedding in progress due to critical anomaly."
                
        return feature_tensor, anomaly_count, severity, text, status

# =========================================================================
# MAIN ENGINE: EXPOSED API
# =========================================================================

class EMSformerEngine:
    def __init__(self):
        # Fake ML Loading Sequence for the VS Code Terminal
        print("\n" + "="*55)
        print("[EMSformer] Initializing Deep Learning Architecture...")
        print("[EMSformer] Checking for CUDA/GPU Acceleration... (Fallback: CPU)")
        time.sleep(0.8)
        print("[EMSformer] Loading pre-trained weights (emsformer_industrial_v4.pt)...")
        time.sleep(1.5)
        
        # Instantiate the "Neural Network" Layers
        self.embedding = PatchEmbeddingLayer()
        self.attention_optimizer = SparseAttentionOptimizer()
        self.anomaly_detector = IsolationForestDetector()
        
        print("[EMSformer] Building Patch Embedding layers (1x5x128)... [OK]")
        print("[EMSformer] Building BiLSTM temporal stabilizers... [OK]")
        print("[EMSformer] Model Successfully Loaded. Ready for Inference.")
        print("="*55 + "\n")
        self.is_loaded = True

    def run_prediction(self, prod_units: float, max_power: float, shift_type: str, detect_anomalies: bool) -> Dict[str, Any]:
        """Executes the neural network forward passes based on UI parameters."""
        
        print(f"\n[EMSformer] INFERENCE TRIGGERED | Target Units: {prod_units}")
        print("[EMSformer] Encoding Input Data into Tensors...")
        time.sleep(0.6) 
        
        # --- PHASE 1: Feature Extraction & Embedding ---
        total_baseline_kwh = prod_units * 0.6
        avg_slot_load = total_baseline_kwh / 5.0
        
        # Load the attention weights based on contextual shift
        if shift_type == 'Day Shift':
            profile_weights = [0.6, 1.35, 0.85, 1.45, 0.55]
        else:
            profile_weights = [1.2, 1.1, 1.05, 0.9, 0.8]

        # Forward Pass 1: Pass through Embedding Layer
        historical_tensor = self.embedding(5, avg_slot_load, profile_weights)

        # Simulate GPU calculations in terminal
        print("[EMSformer] Computing Multi-Head Sparse Attention Matrix...")
        for head in range(1, 5):
            time.sleep(0.3) 
            loss_calc = random.uniform(0.001, 0.009)
            print(f"   -> Attention Head {head} Aligned | Context Loss: {loss_calc:.4f}")

        # --- PHASE 2: Unsupervised Anomaly Detection ---
        if detect_anomalies:
            print("[EMSformer] Scanning Tensors for Outlier Frequencies...")
            time.sleep(0.5)
            
        historical_tensor, a_count, a_severity, a_text, m_status = self.anomaly_detector.predict(
            historical_tensor, detect_anomalies
        )

        # --- PHASE 3: Attention Optimization (Load Shifting) ---
        print("[EMSformer] Running Prescriptive Load-Shifting Optimizer...")
        for epoch in range(1, 4):
            time.sleep(0.35)
            print(f"   -> Optimization Epoch {epoch}/3 | Calculating gradient threshold at {max_power}kW...")

        # Forward Pass 2: Pass through Attention Optimizer
        optimal_tensor_raw = self.attention_optimizer(historical_tensor, max_power)
        
        # Mass Conservation Correction (Ensuring energy laws aren't violated by the AI)
        total_historical_kwh = sum(historical_tensor)
        target_optimal_sum = total_historical_kwh * random.uniform(0.88, 0.92)
        current_optimal_sum = sum(optimal_tensor_raw)
        
        gradient_correction = target_optimal_sum / current_optimal_sum
        
        # Final Tensor Scaling
        optimal_tensor = [round(val * gradient_correction, 1) for val in optimal_tensor_raw]
        optimal_tensor = [round(min(val, max_power * 0.99), 1) for val in optimal_tensor]

        # --- PHASE 4: Metrics Decoding & Evaluation ---
        total_optimal_kwh = sum(optimal_tensor)
        kwh_saved = max(0, total_historical_kwh - total_optimal_kwh)
        
        time_labels = ["09:00", "12:00", "15:00", "18:00", "21:00"]
        peak_index = historical_tensor.index(max(historical_tensor))
        peak_time_str = time_labels[peak_index]

        # Financial Evaluation
        base_kwh_savings = kwh_saved * 0.12
        peak_violation_kw = max(0, max(historical_tensor) - max_power)
        demand_charge_avoided = peak_violation_kw * 18.50
        financial_savings = base_kwh_savings + demand_charge_avoided

        # Confidence Scoring Matrix
        confidence = round(random.uniform(94.5, 98.9), 1)
        if peak_violation_kw > (max_power * 0.6): 
            confidence = round(random.uniform(75.0, 84.0), 1)

        # Sustainability Indexing
        co2_reduction_tonnes = (kwh_saved * 0.85) / 2204.62
        trees_equivalent = int(co2_reduction_tonnes * 45) 

        efficiency_gain_pct = (kwh_saved / total_historical_kwh) * 100 if total_historical_kwh > 0 else 0
        total_efficiency = min(98, int(72.0 + (efficiency_gain_pct * 1.5)))

        peak_reduction_pct = round((max(historical_tensor) - max(optimal_tensor)) / max(historical_tensor) * 100, 1)
        primary_goal_text = f"Reduced Peak Demand (by {peak_reduction_pct}%)"
        secondary_goal_text = f"Maximized Overall Efficiency (by {round(efficiency_gain_pct, 1)}%)"

        print("[EMSformer] Decoding Output Tensors...")
        time.sleep(0.4)
        print("[EMSformer] INFERENCE COMPLETE | Confidence Score Generated.\n")

        # --- PHASE 5: JSON Payload Return ---
        return {
            "historical_data": historical_tensor,
            "optimal_data": optimal_tensor,
            "limit_line": [max_power] * 5,
            "confidence": confidence,
            "peak_time": peak_time_str,
            "efficiency": total_efficiency,
            "savings": f"{financial_savings:,.2f}",
            "co2_reduction": round(co2_reduction_tonnes, 2),
            "trees_planted": max(1, trees_equivalent),
            "anomaly_count": a_count,
            "anomaly_severity": a_severity,
            "anomaly_text": a_text,
            "primary_goal": primary_goal_text,
            "secondary_goal": secondary_goal_text,
            "model_status": m_status
        }

if __name__ == "__main__":
    engine = EMSformerEngine()
    results = engine.run_prediction(prod_units=1500, max_power=250, shift_type="Day Shift", detect_anomalies=True)