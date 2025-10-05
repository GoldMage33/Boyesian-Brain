#!/usr/bin/env python3
"""
Enhanced Bayesian Brain Demonstration

This demo showcases the comprehensive data tracking including:
- Phrase pattern recognition
- Mood analysis
- Endogenous factor tracking
- Real-time Bayesian inference
"""

import sys
import os
import time
import json
from datetime import datetime

# Add the data directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'data'))

from realtime_bayesian_brain import BayesianBrain

def demo_comprehensive_analysis():
    """Demonstrate comprehensive text analysis capabilities."""
    print("🧠 Enhanced Bayesian Brain - Comprehensive Analysis Demo")
    print("=" * 60)
    
    # Create enhanced Bayesian Brain
    brain = BayesianBrain(
        initial_prior=0.5,
        learning_rate=0.15,
        memory_length=300
    )
    
    # Start real-time processing
    brain.start_realtime_processing()
    
    # Sample journal entries with various moods and patterns
    sample_entries = [
        {
            'text': "I'm feeling really excited about today's research project. I definitely think we're on the right track with this Bayesian approach.",
            'expected_mood': 'positive',
            'expected_patterns': ['certainty', 'cognitive']
        },
        {
            'text': "Maybe I'm not sure about this direction. I feel anxious and worried about the deadline tomorrow.",
            'expected_mood': 'negative', 
            'expected_patterns': ['uncertainty', 'temporal']
        },
        {
            'text': "Looking back on this week, I realized that my sleep quality has been affecting my focus. I plan to adjust my schedule.",
            'expected_mood': 'neutral',
            'expected_patterns': ['reflection', 'planning']
        },
        {
            'text': "I believe this new evidence clearly supports our hypothesis. I'm confident in moving forward with implementation.",
            'expected_mood': 'positive',
            'expected_patterns': ['certainty', 'cognitive']
        },
        {
            'text': "Today I'm exhausted and overwhelmed. Too many meetings and not enough time to think deeply about the problems.",
            'expected_mood': 'negative',
            'expected_patterns': ['temporal']
        }
    ]
    
    print("\n📊 Analyzing Sample Journal Entries:")
    print("-" * 40)
    
    for i, entry in enumerate(sample_entries, 1):
        print(f"\n{i}. Analyzing: \"{entry['text'][:50]}...\"")
        
        # Perform comprehensive analysis
        analysis = brain.analyze_text_comprehensive(entry['text'])
        
        # Add evidence to brain
        evidence_value = 0.5 + (analysis['mood_score'] * 0.3)
        brain.add_evidence(evidence_value, context=analysis)
        
        # Display results
        print(f"   Mood Score: {analysis['mood_score']:.3f} (expected: {entry['expected_mood']})")
        print(f"   Phrases: {analysis['phrases']}")
        print(f"   Endogenous Factors: {len(analysis['endogenous'])} tracked")
        print(f"   Evidence Value: {evidence_value:.3f}")
        
        # Show some key endogenous factors
        endogenous = analysis['endogenous']
        print(f"   Time Context: Hour {endogenous['time_of_day']}, Day {endogenous['day_of_week']}")
        print(f"   Text Metrics: {endogenous['text_length']} chars, {endogenous['sentence_count']} sentences")
        
        time.sleep(1)  # Brief pause for readability
    
    # Get final brain state
    print("\n🎯 Final Brain State:")
    print("-" * 25)
    final_state = brain.get_state_summary()
    
    for key, value in final_state.items():
        if key == 'prediction':
            print(f"  {key}: {value['prediction']:.3f} ({value['trend']})")
        else:
            print(f"  {key}: {value}")
    
    # Show mood tracking over time
    print("\n📈 Mood Tracking Summary:")
    print("-" * 30)
    mood_scores = [v for v in brain.mood_indicators.values()]
    if mood_scores:
        avg_mood = sum(mood_scores) / len(mood_scores)
        print(f"  Average Mood Score: {avg_mood:.3f}")
        print(f"  Mood Range: {min(mood_scores):.3f} to {max(mood_scores):.3f}")
        print(f"  Total Mood Samples: {len(mood_scores)}")
    
    # Show phrase pattern summary
    print("\n🔍 Phrase Pattern Analysis:")
    print("-" * 35)
    all_phrases = []
    for phrase_list in brain.phrase_patterns.values():
        all_phrases.extend(phrase_list)
    
    if all_phrases:
        from collections import Counter
        phrase_counts = Counter(all_phrases)
        print("  Most Common Patterns:")
        for pattern, count in phrase_counts.most_common(5):
            print(f"    {pattern}: {count} occurrences")
    
    # Demonstrate real-time endogenous factor tracking
    print("\n⏰ Endogenous Factor Trends:")
    print("-" * 35)
    if brain.endogenous_factors:
        recent_factors = list(brain.endogenous_factors.values())[-3:]  # Last 3 entries
        
        avg_energy = sum(f.get('energy_level', 0) for f in recent_factors) / len(recent_factors)
        avg_text_length = sum(f.get('text_length', 0) for f in recent_factors) / len(recent_factors)
        
        print(f"  Recent Average Energy Mentions: {avg_energy:.1f}")
        print(f"  Recent Average Text Length: {avg_text_length:.0f} characters")
        
        # Time distribution
        hours = [f.get('time_of_day', 0) for f in recent_factors]
        print(f"  Entry Times: {hours} (hours of day)")
    
    # Cleanup
    brain.stop_realtime_processing()
    
    print("\n✅ Comprehensive Analysis Demo Completed!")
    print("\nKey Features Demonstrated:")
    print("  ✓ Mood lexicon analysis")
    print("  ✓ Phrase pattern recognition")  
    print("  ✓ Endogenous factor tracking")
    print("  ✓ Real-time Bayesian belief updating")
    print("  ✓ Semantic clustering")
    print("  ✓ Historical trend analysis")

def demo_real_world_scenario():
    """Demonstrate a real-world journaling scenario."""
    print("\n" + "="*60)
    print("🌟 Real-World Bayesian Brain Journaling Scenario")
    print("="*60)
    
    brain = BayesianBrain(initial_prior=0.6, learning_rate=0.2)
    brain.start_realtime_processing()
    
    # Simulate a week of journal entries
    weekly_entries = [
        "Monday morning: I'm excited to start this new project. I feel energetic and confident about the goals we've set.",
        "Tuesday evening: Maybe I was too optimistic yesterday. The implementation is more complex than I thought. Feeling a bit anxious.",
        "Wednesday afternoon: After talking with the team, I understand the challenges better. I believe we can solve this with more time.",
        "Thursday night: I'm tired and frustrated. This bug has been consuming my whole day. I definitely need a break tomorrow.",
        "Friday morning: Looking back on this week, I realized that my stress levels correlate with my sleep quality. Planning to prioritize rest.",
        "Weekend reflection: I'm grateful for the learning opportunities this week provided. I feel optimistic about next week's approach."
    ]
    
    print("\n📅 Processing Week of Journal Entries:")
    
    for day, entry in enumerate(weekly_entries, 1):
        print(f"\nDay {day}: {entry[:40]}...")
        
        analysis = brain.analyze_text_comprehensive(entry)
        evidence = 0.5 + (analysis['mood_score'] * 0.25)
        brain.add_evidence(evidence, context={'day': day, 'analysis': analysis})
        
        current_state = brain.get_state_summary()
        print(f"  Mood: {analysis['mood_score']:+.2f} | Belief: {current_state['current_belief']:.3f} | Phrases: {len(analysis['phrases'])}")
        
        time.sleep(0.5)
    
    # Final analysis
    print(f"\n📊 Week Summary:")
    print(f"  Final Belief State: {brain.current_belief:.3f}")
    print(f"  Total Updates: {brain.total_updates}")
    print(f"  Belief Evolution: {brain.belief_history[0]:.3f} → {brain.belief_history[-1]:.3f}")
    
    # Mood progression
    moods = list(brain.mood_indicators.values())
    print(f"  Mood Journey: {moods[0]:+.2f} → {moods[-1]:+.2f}")
    
    brain.stop_realtime_processing()
    print("\n✅ Real-world scenario complete!")

if __name__ == "__main__":
    try:
        demo_comprehensive_analysis()
        demo_real_world_scenario()
        
        print("\n" + "="*60)
        print("🎓 Enhanced Bayesian Brain System Ready!")
        print("="*60)
        print("\nTo use the integrated journal with these features:")
        print("  python3 data/integrated_journal.py")
        print("\nNew capabilities include:")
        print("  • Comprehensive mood analysis")
        print("  • Phrase pattern recognition")
        print("  • Endogenous factor tracking")
        print("  • Enhanced real-time inference")
        print("  • Multi-dimensional data correlation")
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during demo: {e}")
        import traceback
        traceback.print_exc()
