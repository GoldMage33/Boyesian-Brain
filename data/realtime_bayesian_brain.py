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
import re
from datetime import datetime
from collections import deque, defaultdict, Counter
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
        
        # Enhanced data tracking
        self.phrase_patterns = defaultdict(list)  # Track recurring phrases
        self.mood_indicators = defaultdict(float)  # Mood-related words and scores
        self.endogenous_factors = defaultdict(list)  # Time, context, physiological
        self.semantic_clusters = defaultdict(list)  # Grouped concepts
        
        # Real-time processing
        self.evidence_queue = queue.Queue()
        self.is_running = False
        self.processor_thread = None
        
        # Statistics
        self.total_updates = 0
        self.correct_predictions = 0
        self.start_time = None
        
        # Initialize enhanced analyzers
        self._setup_mood_lexicon()
        self._setup_phrase_patterns()
        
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
    
    def _setup_mood_lexicon(self):
        """Initialize mood detection lexicon."""
        self.mood_lexicon = {
            # Positive emotions
            'happy': 0.8, 'joy': 0.9, 'excited': 0.85, 'optimistic': 0.7,
            'confident': 0.75, 'peaceful': 0.6, 'grateful': 0.8, 'energetic': 0.7,
            'motivated': 0.75, 'content': 0.6, 'satisfied': 0.65, 'proud': 0.7,
            
            # Negative emotions
            'sad': -0.7, 'angry': -0.8, 'frustrated': -0.75, 'anxious': -0.8,
            'worried': -0.7, 'stressed': -0.85, 'depressed': -0.9, 'tired': -0.6,
            'overwhelmed': -0.8, 'confused': -0.5, 'disappointed': -0.7,
            
            # Neutral/transitional
            'okay': 0.0, 'fine': 0.1, 'normal': 0.0, 'calm': 0.3, 'focused': 0.4,
            'thoughtful': 0.2, 'reflective': 0.1, 'curious': 0.3
        }
    
    def _setup_phrase_patterns(self):
        """Initialize common phrase pattern recognition."""
        self.phrase_patterns_dict = {
            'certainty': [r'i know', r'definitely', r'certainly', r'obviously', r'clearly'],
            'uncertainty': [r'maybe', r'perhaps', r'not sure', r'i think', r'possibly'],
            'temporal': [r'today', r'yesterday', r'tomorrow', r'this week', r'recently'],
            'cognitive': [r'i believe', r'i feel', r'i understand', r'i realize', r'i notice'],
            'planning': [r'will do', r'going to', r'plan to', r'intend to', r'want to'],
            'reflection': [r'looking back', r'in retrospect', r'i learned', r'realized']
        }
    
    def analyze_text_comprehensive(self, text):
        """
        Comprehensive text analysis including mood, phrases, and context.
        
        Args:
            text: Input text to analyze
            
        Returns:
            dict: Analysis results with mood, phrases, patterns
        """
        if not text:
            return {'mood_score': 0.0, 'phrases': [], 'patterns': {}, 'endogenous': {}}
        
        text_lower = text.lower()
        
        # Mood analysis
        mood_score = self._analyze_mood(text_lower)
        
        # Phrase pattern analysis
        phrase_patterns = self._analyze_phrases(text_lower)
        
        # Endogenous factors
        endogenous_factors = self._analyze_endogenous_factors(text_lower)
        
        # Semantic analysis
        semantic_info = self._analyze_semantics(text_lower)
        
        # Store in memory
        timestamp = datetime.now()
        self.mood_indicators[timestamp] = mood_score
        self.phrase_patterns[timestamp].extend(phrase_patterns)
        self.endogenous_factors[timestamp] = endogenous_factors
        
        return {
            'mood_score': mood_score,
            'phrases': phrase_patterns,
            'patterns': semantic_info,
            'endogenous': endogenous_factors,
            'timestamp': timestamp
        }
    
    def _analyze_mood(self, text):
        """Analyze mood from text using lexicon approach."""
        words = re.findall(r'\b\w+\b', text)
        mood_scores = []
        
        for word in words:
            if word in self.mood_lexicon:
                mood_scores.append(self.mood_lexicon[word])
        
        if mood_scores:
            return np.mean(mood_scores)
        return 0.0
    
    def _analyze_phrases(self, text):
        """Extract and categorize phrase patterns."""
        found_patterns = []
        
        for category, patterns in self.phrase_patterns_dict.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    found_patterns.append(category)
                    break
        
        return found_patterns
    
    def _analyze_endogenous_factors(self, text):
        """Analyze endogenous circumstances from text."""
        now = datetime.now()
        
        factors = {
            'time_of_day': now.hour,
            'day_of_week': now.weekday(),
            'text_length': len(text),
            'sentence_count': len(re.split(r'[.!?]+', text)),
            'question_marks': text.count('?'),
            'exclamation_marks': text.count('!'),
            'capitalization_ratio': sum(1 for c in text if c.isupper()) / max(len(text), 1)
        }
        
        # Sleep/energy indicators
        sleep_words = ['tired', 'sleepy', 'exhausted', 'energetic', 'awake', 'alert']
        factors['energy_level'] = sum(1 for word in sleep_words if word in text)
        
        # Physical state indicators
        physical_words = ['hungry', 'full', 'thirsty', 'cold', 'warm', 'comfortable']
        factors['physical_state'] = sum(1 for word in physical_words if word in text)
        
        return factors
    
    def _analyze_semantics(self, text):
        """Basic semantic clustering of concepts."""
        # Simple keyword clustering
        clusters = {
            'work': ['work', 'job', 'career', 'project', 'meeting', 'deadline'],
            'personal': ['family', 'friend', 'relationship', 'home', 'personal'],
            'health': ['health', 'exercise', 'diet', 'sleep', 'doctor', 'medical'],
            'learning': ['learn', 'study', 'read', 'research', 'understand', 'knowledge'],
            'emotion': ['feel', 'emotion', 'mood', 'happy', 'sad', 'angry', 'love']
        }
        
        found_clusters = {}
        words = re.findall(r'\b\w+\b', text)
        
        for cluster_name, keywords in clusters.items():
            matches = sum(1 for word in words if word in keywords)
            if matches > 0:
                found_clusters[cluster_name] = matches
        
        return found_clusters
    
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
