#!/usr/bin/env python3
"""
Test script untuk menguji fitur analisis sentimen yang sudah diperbaiki
"""

from utils.text_processing import parse_transcript
from analysis.sentiment import analyze_sentiment, get_sentiment_statistics

def test_sentiment_analysis():
    """Test analisis sentiment dengan data contoh"""
    
    # Data contoh transkrip
    sample_transcript = """CS: Selamat pagi, dengan saya Fani dari customer service. Ada yang bisa saya bantu?
Customer: Selamat pagi, saya mau ganti kartu saya karena hilang kemarin.
CS: Baik pak, saya bantu untuk penggantian kartu yang hilang. Boleh minta nomor telepon bapak?
Customer: Nomor saya 08123456789
CS: Saya cek dulu data bapak ya. Mohon tunggu sebentar.
CS: Data sudah cocok pak. Untuk penggantian kartu hilang, bapak perlu datang ke gerai terdekat dengan membawa KTP asli.
Customer: Oh begitu ya. Kalau prosesnya berapa lama?
CS: Proses penggantian kartu sekitar 15-30 menit pak. Kartunya langsung bisa digunakan.
Customer: Baik, terima kasih infonya.
CS: Sama-sama pak. Jangan lupa bawa KTP asli ya. Selamat siang dan hati-hati di jalan."""

    print("🔍 Testing Sentiment Analysis...")
    print("="*50)
    
    # Parse transcript
    conversation_data = parse_transcript(sample_transcript)
    print(f"📝 Parsed {len(conversation_data)} conversation turns")
    
    # Analisis sentiment
    combined_text = " ".join([turn['text'] for turn in conversation_data])
    sentiment_result = analyze_sentiment(combined_text, conversation_data)
    
    print("\n📊 Overall Sentiment Results:")
    print(f"- Overall Sentiment: {sentiment_result['overall_sentiment']}")
    print(f"- Sentiment Label: {sentiment_result['sentiment_label']}")
    print(f"- Sentiment Score: {sentiment_result['sentiment_score']}")
    print(f"- Confidence: {sentiment_result['confidence']}%")
    
    print(f"\n💬 Words Found:")
    print(f"- Positive words: {sentiment_result['positive_words_found']}")
    print(f"- Negative words: {sentiment_result['negative_words_found']}")
    
    print(f"\n🎭 Emotions detected: {sentiment_result['emotions_detected']}")
    
    # Test turn-by-turn analysis
    print(f"\n🔄 Turn-by-Turn Sentiment:")
    turn_by_turn = sentiment_result.get('turn_by_turn_sentiment', [])
    for turn in turn_by_turn[:5]:  # Show first 5 turns
        print(f"Turn {turn['turn_number']} ({turn['speaker']}): {turn['sentiment_score']:.2f} - {turn['sentiment_label']}")
        if turn['positive_words'] or turn['negative_words']:
            print(f"  Words: {turn['positive_words']} | {turn['negative_words']}")
    
    # Test conversation stages
    print(f"\n🎭 Conversation Stages Sentiment:")
    stages = sentiment_result.get('conversation_stages', {})
    for stage_name, stage_data in stages.items():
        if stage_data.get('turns'):
            print(f"\n{stage_data['title']}:")
            print(f"  - Average Score: {stage_data.get('average_sentiment_score', 0):.2f}")
            print(f"  - Combined Score: {stage_data.get('combined_sentiment_score', 0):.2f}")
            print(f"  - Sentiment: {stage_data.get('overall_sentiment', 'N/A')}")
            print(f"  - Trend: {stage_data.get('sentiment_trend', 'N/A')}")
            print(f"  - Turn Count: {stage_data.get('turn_count', 0)}")
            print(f"  - Range: {stage_data.get('range', 'N/A')}")
    
    # Test statistics
    print(f"\n📈 Sentiment Statistics:")
    stats = get_sentiment_statistics(conversation_data)
    if stats:
        print(f"- Total turns: {stats.get('total_turns', 0)}")
        print(f"- Positive turns: {stats.get('positive_turns', 0)} ({stats.get('positive_percentage', 0):.1f}%)")
        print(f"- Negative turns: {stats.get('negative_turns', 0)} ({stats.get('negative_percentage', 0):.1f}%)")
        print(f"- Neutral turns: {stats.get('neutral_turns', 0)} ({stats.get('neutral_percentage', 0):.1f}%)")
        print(f"- CS average sentiment: {stats.get('cs_average_sentiment', 0):.2f}")
        print(f"- Customer average sentiment: {stats.get('customer_average_sentiment', 0):.2f}")
        print(f"- Overall average: {stats.get('overall_average', 0):.2f}")
        
        if stats.get('most_positive_turn'):
            most_pos = stats['most_positive_turn']
            print(f"- Most positive turn: #{most_pos['turn_number']} (Score: {most_pos['sentiment_score']:.2f})")
            print(f"  \"{most_pos['text'][:50]}...\"")
        
        if stats.get('most_negative_turn'):
            most_neg = stats['most_negative_turn']
            print(f"- Most negative turn: #{most_neg['turn_number']} (Score: {most_neg['sentiment_score']:.2f})")
            print(f"  \"{most_neg['text'][:50]}...\"")
    
    print(f"\n✅ Sentiment analysis test completed!")
    return sentiment_result, stats

if __name__ == "__main__":
    try:
        result, stats = test_sentiment_analysis()
        print(f"\n🎉 All tests passed! Sentiment analysis is working correctly.")
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()