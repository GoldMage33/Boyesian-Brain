#!/usr/bin/env python3
"""
Real-time Bayesian Brain Algorithm

A continuous learning system that updates beliefs in real-time as new evidence arrives.
Implements the core components of Bayesian inference with streaming data processing.
"""

import numpy as np
import time
import threading
import queue
from datetime import datetime
from collections import deque
import json
import math


class BayesianBrain:
    """
    Real-time Bayesian inference engine that continuously updates beliefs.
    
    Core Components:
    1. Prior beliefs (initial state)
    2. Likelihood calculator (evidence assessment)
    3. Posterior updater (belief revision)
    4. Prediction engine (future state estimation)
    """
    
    def __init__(self, initial_prior=0.5, learning_rate=0.1, memory_length=100):
        """
        Initialize the Bayesian Brain.
        
        Args:
            initial_prior: Starting belief probability (0-1)
            learning_rate: How quickly to adapt to new evidence (0-1)
            memory_length: Number of recent observations to remember
        """
        # Core Bayesian components
        self.prior = initial_prior
        self.current_belief = initial_prior
        self.learning_rate = learning_rate
        
        # Memory and tracking
        self.evidence_history = deque(maxlen=memory_length)
        self.belief_history = deque(maxlen=memory_length)
        self.prediction_accuracy = deque(maxlen=memory_length)
        
        # Real-time processing
        self.evidence_queue = queue.Queue()
        self.is_running = False
        self.processor_thread = None
        
        # Statistics
        self.total_updates = 0
        self.correct_predictions = 0
        self.start_time = None
        
    def start_realtime_processing(self):
        """Start the real-time evidence processing thread."""
        if not self.is_running:
            self.is_running = True
            self.start_time = datetime.now()
            self.processor_thread = threading.Thread(target=self._process_evidence_stream)
            self.processor_thread.daemon = True
            self.processor_thread.start()
            print(f"🧠 Bayesian Brain started at {self.start_time}")
    
    def stop_realtime_processing(self):
        """Stop the real-time processing."""
        self.is_running = False
        if self.processor_thread:
            self.processor_thread.join(timeout=1.0)
        print("🧠 Bayesian Brain stopped")
    
    def add_evidence(self, evidence, context=None):
        """
        Add new evidence to the processing queue.
        
        Args:
            evidence: Observed data (float 0-1 or boolean)
            context: Optional context information
        """
        timestamp = datetime.now()
        evidence_packet = {
            'evidence': float(evidence),
            'timestamp': timestamp,
            'context': context
        }
        self.evidence_queue.put(evidence_packet)
    
    def _process_evidence_stream(self):
        """Internal method to process evidence in real-time."""
        while self.is_running:
            try:
                # Get evidence with timeout to allow stopping
                evidence_packet = self.evidence_queue.get(timeout=0.1)
                self._update_belief(evidence_packet)
                self.evidence_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error processing evidence: {e}")
    
    def _update_belief(self, evidence_packet):
        """
        Core Bayesian update using incoming evidence.
        
        Implements: P(H|E) = P(E|H) * P(H) / P(E)
        """
        evidence = evidence_packet['evidence']
        timestamp = evidence_packet['timestamp']
        
        # Calculate likelihood P(E|H)
        likelihood = self._calculate_likelihood(evidence)
        
        # Calculate prior P(H) - use current belief as prior
        prior = self.current_belief
        
        # Calculate marginal likelihood P(E)
        marginal_likelihood = (likelihood * prior + 
                             (1 - likelihood) * (1 - prior))
        
        # Bayesian update: P(H|E) = P(E|H) * P(H) / P(E)
        if marginal_likelihood > 0:
            posterior = (likelihood * prior) / marginal_likelihood
        else:
            posterior = prior  # No update if marginal likelihood is 0
        
        # Apply learning rate for gradual adaptation
        updated_belief = (self.learning_rate * posterior + 
                         (1 - self.learning_rate) * self.current_belief)
        
        # Store history
        self.evidence_history.append(evidence)
        self.belief_history.append(updated_belief)
        
        # Update current state
        self.current_belief = updated_belief
        self.total_updates += 1
        
        # Optional: Print real-time updates
        if self.total_updates % 10 == 0:  # Every 10th update
            print(f"🧠 Belief updated: {updated_belief:.3f} "
                  f"(Evidence: {evidence:.3f}, Updates: {self.total_updates})")
    
    def _calculate_likelihood(self, evidence):
        """
        Calculate P(E|H) - how likely is this evidence given our hypothesis.
        
        This is a simplified model - in practice, this would be more sophisticated.
        """
        # Simple likelihood model: evidence closer to current belief is more likely
        distance = abs(evidence - self.current_belief)
        likelihood = 1.0 - distance  # Closer evidence has higher likelihood
        return max(0.01, likelihood)  # Ensure non-zero likelihood
    
    def predict(self, steps_ahead=1):
        """
        Predict future states based on current belief and trends.
        
        Returns:
            dict: Prediction with confidence interval
        """
        if len(self.belief_history) < 2:
            return {
                'prediction': self.current_belief,
                'confidence': 0.5,
                'trend': 'insufficient_data'
            }
        
        # Calculate trend from recent history
        recent_beliefs = list(self.belief_history)[-10:]  # Last 10 beliefs
        if len(recent_beliefs) >= 2:
            trend = recent_beliefs[-1] - recent_beliefs[0]
            trend_per_step = trend / len(recent_beliefs)
        else:
            trend_per_step = 0
        
        # Predict future belief
        predicted_belief = self.current_belief + (trend_per_step * steps_ahead)
        predicted_belief = max(0.0, min(1.0, predicted_belief))  # Clamp to [0,1]
        
        # Calculate confidence based on recent prediction accuracy
        confidence = self._calculate_confidence()
        
        return {
            'prediction': predicted_belief,
            'confidence': confidence,
            'trend': 'increasing' if trend_per_step > 0.01 else 
                    'decreasing' if trend_per_step < -0.01 else 'stable'
        }
    
    def _calculate_confidence(self):
        """Calculate confidence in predictions based on historical accuracy."""
        if not self.prediction_accuracy:
            return 0.5
        
        recent_accuracy = list(self.prediction_accuracy)[-20:]  # Last 20 predictions
        avg_accuracy = sum(recent_accuracy) / len(recent_accuracy)
        return avg_accuracy
    
    def get_state_summary(self):
        """Get current state of the Bayesian Brain."""
        runtime = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        
        return {
            'current_belief': self.current_belief,
            'total_updates': self.total_updates,
            'runtime_seconds': runtime,
            'updates_per_second': self.total_updates / max(1, runtime),
            'evidence_queue_size': self.evidence_queue.qsize(),
            'memory_usage': len(self.evidence_history),
            'prediction': self.predict(),
            'is_running': self.is_running
        }
    
    def export_history(self, filename=None):
        """Export the learning history for analysis."""
        if not filename:
            filename = f"bayesian_brain_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        history_data = {
            'evidence_history': list(self.evidence_history),
            'belief_history': list(self.belief_history),
            'final_belief': self.current_belief,
            'total_updates': self.total_updates,
            'learning_rate': self.learning_rate,
            'export_timestamp': datetime.now().isoformat()
        }
        
        with open(filename, 'w') as f:
            json.dump(history_data, f, indent=2)
        
        print(f"📊 History exported to {filename}")
        return filename


class BayesianBrainSimulator:
    """
    Simulator to generate realistic evidence streams for testing the Bayesian Brain.
    """
    
    def __init__(self, brain, pattern_type='oscillating'):
        self.brain = brain
        self.pattern_type = pattern_type
        self.simulation_thread = None
        self.is_simulating = False
        self.step_count = 0
    
    def start_simulation(self, duration_seconds=60, evidence_rate=2.0):
        """
        Start generating evidence for the brain to process.
        
        Args:
            duration_seconds: How long to run simulation
            evidence_rate: Evidence points per second
        """
        self.is_simulating = True
        self.simulation_thread = threading.Thread(
            target=self._run_simulation, 
            args=(duration_seconds, evidence_rate)
        )
        self.simulation_thread.daemon = True
        self.simulation_thread.start()
        print(f"🎯 Simulation started: {self.pattern_type} pattern for {duration_seconds}s")
    
    def stop_simulation(self):
        """Stop the evidence simulation."""
        self.is_simulating = False
        if self.simulation_thread:
            self.simulation_thread.join(timeout=1.0)
        print("🎯 Simulation stopped")
    
    def _run_simulation(self, duration_seconds, evidence_rate):
        """Internal simulation loop."""
        start_time = time.time()
        sleep_interval = 1.0 / evidence_rate
        
        while self.is_simulating and (time.time() - start_time) < duration_seconds:
            # Generate evidence based on pattern
            evidence = self._generate_evidence()
            
            # Add context for analysis
            context = {
                'pattern': self.pattern_type,
                'step': self.step_count,
                'simulation_time': time.time() - start_time
            }
            
            self.brain.add_evidence(evidence, context)
            self.step_count += 1
            
            time.sleep(sleep_interval)
    
    def _generate_evidence(self):
        """Generate evidence based on the selected pattern."""
        t = self.step_count * 0.1  # Time parameter
        
        if self.pattern_type == 'oscillating':
            # Sine wave pattern
            return 0.5 + 0.3 * math.sin(t)
        
        elif self.pattern_type == 'trending_up':
            # Gradual increase with noise
            trend = min(0.9, 0.1 + t * 0.02)
            noise = np.random.normal(0, 0.1)
            return max(0.1, min(0.9, trend + noise))
        
        elif self.pattern_type == 'trending_down':
            # Gradual decrease with noise
            trend = max(0.1, 0.9 - t * 0.02)
            noise = np.random.normal(0, 0.1)
            return max(0.1, min(0.9, trend + noise))
        
        elif self.pattern_type == 'random':
            # Pure random evidence
            return np.random.random()
        
        elif self.pattern_type == 'step_function':
            # Step changes every 50 steps
            return 0.8 if (self.step_count // 50) % 2 == 0 else 0.2
        
        else:
            return 0.5  # Default neutral evidence


def demo_realtime_bayesian_brain():
    """
    Demonstration of the real-time Bayesian Brain algorithm.
    """
    print("🧠 Bayesian Brain Real-time Demo")
    print("=" * 50)
    
    # Create Bayesian Brain
    brain = BayesianBrain(
        initial_prior=0.5,
        learning_rate=0.2,
        memory_length=200
    )
    
    # Start real-time processing
    brain.start_realtime_processing()
    
    # Create simulator
    simulator = BayesianBrainSimulator(brain, pattern_type='oscillating')
    
    try:
        # Run simulation
        simulator.start_simulation(duration_seconds=30, evidence_rate=3.0)
        
        # Monitor progress
        for i in range(30):
            time.sleep(1)
            state = brain.get_state_summary()
            
            print(f"Step {i+1:2d}: Belief={state['current_belief']:.3f}, "
                  f"Updates={state['total_updates']}, "
                  f"Prediction={state['prediction']['prediction']:.3f} "
                  f"({state['prediction']['trend']})")
        
        # Final results
        print("\n🎯 Final Results:")
        final_state = brain.get_state_summary()
        for key, value in final_state.items():
            if key != 'prediction':
                print(f"  {key}: {value}")
            else:
                print(f"  prediction: {value['prediction']:.3f} ({value['trend']})")
        
        # Export history
        brain.export_history()
        
    except KeyboardInterrupt:
        print("\n⏹️  Demo interrupted by user")
    
    finally:
        # Cleanup
        simulator.stop_simulation()
        brain.stop_realtime_processing()
        
    print("✅ Demo completed!")


if __name__ == "__main__":
    demo_realtime_bayesian_brain()
