import os
import streamlit as st
from utils.text_processing import parse_transcript, get_conversation_stats
from analysis.sentiment import analyze_sentiment
from analysis.politeness import analyze_politeness, analyze_conversation_politeness
from analysis.empathy import analyze_empathy, analyze_conversation_empathy
from analysis.dynamics import analyze_dynamics
from analysis.compliance import analyze_compliance, display_conversation_segments
from analysis.classification import analyze_conversation_category, get_category_description, get_category_priority
from analysis.performance import calculate_cs_performance_score, get_performance_summary
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# Page configuration
st.set_page_config(
    page_title="CS Performance Evaluator",
    page_icon="📞",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.metric-card {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 0.5rem;
    border-left: 4px solid #1f77b4;
}
.success-metric {
    border-left-color: #28a745;
}
.warning-metric {
    border-left-color: #ffc107;
}
.danger-metric {
    border-left-color: #dc3545;
}
</style>
""", unsafe_allow_html=True)

st.title("📞 Analisis Performa Customer Service GRAPARI")
st.markdown("**Evaluasi komprehensif interaksi CS-Customer melalui analisis teks transkrip percakapan**")

# --- Sidebar untuk Upload dan Pengaturan ---
with st.sidebar:
    st.header("📁 Upload Transkrip")
    uploaded_file = st.file_uploader(
        "Pilih file transkrip (.txt)", 
        type="txt",
        help="Upload file transkrip percakapan antara CS dan customer"
    )
    
    st.header("📋 Format yang Didukung")
    with st.expander("Format Standar"):
        st.code("""CS: Selamat pagi, ada yang bisa saya bantu?
Customer: Pagi, saya ada keluhan mengenai pesanan saya.
CS: Baik, bisa sebutkan nomor pesanannya?""")
    
    with st.expander("Format dengan Timestamp"):
        st.code("""00:00
Selamat siang dengan saya Fani...

00:20
Mau diganti kartunya mau ke jaringan 4G...""")
    
    st.header("⚙️ Pengaturan Analisis")
    show_detailed_analysis = st.checkbox("Tampilkan Analisis Detail", value=True)
    show_recommendations = st.checkbox("Tampilkan Rekomendasi", value=True)

def create_dynamics_chart(dynamics_result):
    """Membuat chart untuk dinamika percakapan"""
    # Pie chart untuk distribusi bicara
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Distribusi Kata', 'Distribusi Giliran'),
        specs=[[{'type':'domain'}, {'type':'domain'}]]
    )
    
    # Word distribution
    fig.add_trace(go.Pie(
        labels=['CS', 'Customer'],
        values=[dynamics_result['cs_talk_duration'], dynamics_result['customer_talk_duration']],
        name="Kata",
        marker_colors=['#1f77b4', '#ff7f0e']
    ), 1, 1)
    
    # Turn distribution
    fig.add_trace(go.Pie(
        labels=['CS', 'Customer'],
        values=[dynamics_result['cs_turns'], dynamics_result['customer_turns']],
        name="Giliran",
        marker_colors=['#2ca02c', '#d62728']
    ), 1, 2)
    
    fig.update_layout(
        title_text="Dinamika Percakapan",
        showlegend=True
    )
    
    return fig

def display_performance_overview(performance_result):
    """Menampilkan overview skor performa CS utama"""
    try:
        summary = get_performance_summary(performance_result)
        
        # Safe access to performance data with defaults
        overall_score = performance_result.get('overall_score', 0)
        grade = performance_result.get('grade', 'N/A')
        category = performance_result.get('category', 'No Data')
        grade_emoji = summary.get('grade_emoji', '📊')
        
        # Main Performance Score - Large Display
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.markdown(f"""
            <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 15px; color: white; margin-bottom: 1rem;">
                <h1 style="font-size: 4rem; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">{grade_emoji}</h1>
                <h2 style="font-size: 3rem; margin: 0.5rem 0; text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">{overall_score}/100</h2>
                <h3 style="margin: 0; opacity: 0.9;">{grade} - {category}</h3>
            </div>
            """, unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Error displaying performance overview: {str(e)}")
        st.info("📊 Performance data tidak tersedia")
    
    with col2:
        if summary['top_strength']:
            st.markdown(f"""
            <div class="metric-card success-metric">
                <h4>� Kekuatan Utama</h4>
                <h3>{summary['top_strength']['aspect']}</h3>
                <p>{summary['top_strength']['score']}/100</p>
            </div>
            """, unsafe_allow_html=True)
        
    with col3:
        if summary['main_weakness']:
            st.markdown(f"""
            <div class="metric-card warning-metric">
                <h4>🎯 Area Perbaikan</h4>
                <h3>{summary['main_weakness']['aspect']}</h3>
                <p>{summary['main_weakness']['score']}/100</p>
            </div>
            """, unsafe_allow_html=True)

def display_component_scores(performance_result):
    """Menampilkan breakdown skor per komponen"""
    component_scores = performance_result['component_scores']
    
    # Create radar chart untuk component scores
    categories = list(component_scores.keys())
    scores = [component_scores[cat]['score'] for cat in categories]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=[cat.title() for cat in categories],
        fill='toself',
        name='Skor Komponen',
        line_color='rgba(102, 126, 234, 0.8)',
        fillcolor='rgba(102, 126, 234, 0.2)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=False,
        title="Breakdown Skor Performa",
        height=400
    )
    
    st.plotly_chart(fig, width='stretch')
    
    # Component details table
    st.subheader("📊 Detail Skor Komponen")
    
    component_data = []
    for component, data in component_scores.items():
        component_data.append({
            'Komponen': component.title(),
            'Skor': f"{data['score']}/100",
            'Bobot': f"{data['weight']*100:.0f}%",
            'Kontribusi': f"{data['contribution']:.1f}"
        })
    
    df_components = pd.DataFrame(component_data)
    
    # Style the dataframe
    def style_score(val):
        if 'Skor' in val or 'Kontribusi' in val:
            try:
                score = float(val.split('/')[0]) if '/' in val else float(val)
                if score >= 80:
                    return 'background-color: #d4edda; color: #155724'
                elif score >= 60:
                    return 'background-color: #fff3cd; color: #856404'
                else:
                    return 'background-color: #f8d7da; color: #721c24'
            except:
                pass
        return ''
    
    styled_df = df_components.style.map(lambda x: style_score(str(x)))
    st.dataframe(styled_df, width='stretch', hide_index=True)

def display_conversation_table(conversation_data):
    """Menampilkan tabel percakapan dengan styling"""
    df = pd.DataFrame(conversation_data)
    
    # Add styling berdasarkan speaker
    def style_speaker(val):
        if val == 'CS':
            return 'background-color: #e3f2fd'
        elif val == 'Customer':
            return 'background-color: #f3e5f5'
        return ''
    
    if not df.empty:
        # Display dengan styling
        styled_df = df.style.map(style_speaker, subset=['speaker'])
        st.dataframe(styled_df, height=400)
        
        # Conversation statistics
        stats = get_conversation_stats(conversation_data)
        if stats:
            st.subheader("📈 Statistik Percakapan")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Giliran", stats.get('total_turns', 0))
                st.metric("Giliran CS", stats.get('cs_turns', 0))
            with col2:
                st.metric("Total Kata", stats.get('cs_words', 0) + stats.get('customer_words', 0))
                st.metric("Kata CS", stats.get('cs_words', 0))
            with col3:
                st.metric("Rasio Bicara CS", f"{stats.get('cs_talk_ratio', 0):.1%}")
                st.metric("Durasi Total", f"{stats.get('total_duration', 0):.1f}s")

def display_dashboard(conversation_data):
    """Menampilkan dashboard analisis lengkap"""
    
    # Perform comprehensive CS performance analysis
    try:
        with st.spinner("Menganalisis transkrip dan menghitung performa CS..."):
            # Calculate overall CS performance (includes all analyses internally)
            performance_result = calculate_cs_performance_score(conversation_data)
        
        # Validate performance_result
        if not performance_result or not isinstance(performance_result, dict):
            st.error("❌ Performance analysis tidak mengembalikan hasil yang valid")
            performance_result = {}
        
        # Extract individual results from performance analysis with error handling
        detailed_results = performance_result.get('detailed_results', {}) if performance_result else {}
        compliance_result = detailed_results.get('compliance', {}) if detailed_results else {}
        politeness_result = detailed_results.get('politeness', {}) if detailed_results else {}
        empathy_result = detailed_results.get('empathy', {}) if detailed_results else {}
        sentiment_result = detailed_results.get('sentiment', {}) if detailed_results else {}
        dynamics_result = detailed_results.get('dynamics', {}) if detailed_results else {}
        
        # Ensure results are valid dicts (they should already be validated from performance.py)
        if not isinstance(sentiment_result, dict):
            sentiment_result = {}
        
        if not isinstance(dynamics_result, dict):
            dynamics_result = {}
        
        # Debug information (only show in development)
        if st.sidebar.checkbox("🔍 Debug Mode", value=False):
            st.sidebar.subheader("Debug Information")
            st.sidebar.write("**Performance Result Keys:**", list(performance_result.keys()))
            st.sidebar.write("**Detailed Results Keys:**", list(detailed_results.keys()))
            st.sidebar.write("---")
            st.sidebar.write("**Sentiment Result:**")
            st.sidebar.write("  - Type:", type(sentiment_result))
            st.sidebar.write("  - Keys:", list(sentiment_result.keys()) if sentiment_result else "Empty")
            st.sidebar.write("  - Length:", len(sentiment_result) if sentiment_result else 0)
            st.sidebar.write("---")
            st.sidebar.write("**Dynamics Result:**")
            st.sidebar.write("  - Type:", type(dynamics_result))
            st.sidebar.write("  - Keys:", list(dynamics_result.keys()) if dynamics_result else "Empty")
            st.sidebar.write("  - Length:", len(dynamics_result) if dynamics_result else 0)
            st.sidebar.write("---")
            if 'overall_score' in performance_result:
                st.sidebar.write("**Overall Score:**", performance_result['overall_score'])
            else:
                st.sidebar.warning("Overall score not found")
        
    except Exception as e:
        st.error(f"❌ Terjadi kesalahan saat memproses file: {str(e)}")
        st.info("💡 Pastikan format transkrip sudah benar dan coba lagi.")
        # Show error details in debug mode
        if st.checkbox("Show Error Details", value=True):
            import traceback
            st.code(traceback.format_exc())
        st.stop()  # Stop execution if there's an error
    
    # Validate we have performance_result before continuing
    if not performance_result or not isinstance(performance_result, dict):
        st.error("❌ Tidak dapat melanjutkan analisis karena performance_result tidak valid")
        st.stop()
    
    # Display results
    st.header("📊 Hasil Evaluasi Performa CS")
    
    # Performance overview
    try:
        display_performance_overview(performance_result)
    except Exception as e:
        st.error(f"Error displaying performance overview: {e}")
        st.write("Performance data:", performance_result)
    
    st.markdown("---")
    
    # Component breakdown
    display_component_scores(performance_result)
    
    st.markdown("---")
    
    # Classification Results Section
    st.header("🤖 Klasifikasi Kategori Percakapan")
    
    classification_result = detailed_results.get('classification', {}) if detailed_results else {}
    if classification_result.get('classification_success', False):
        # Main metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            category = classification_result.get('category', 'Tidak Diketahui')
            st.metric("Kategori Masalah", category)
            
        with col2:
            confidence = classification_result.get('confidence_percentage', 0)
            st.metric("AI Confidence", f"{confidence}%")
            
        with col3:
            priority = get_category_priority(category)
            st.metric("Prioritas", priority.split(' - ')[0])
            
        with col4:
            method = classification_result.get('classification_method', 'Rule-Based Analysis')
            st.metric("Metode", method)
        
        # Detailed analysis
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 Detail Kategori")
            st.write(f"**Kategori:** {category}")
            st.write(f"**Deskripsi:** {get_category_description(category)}")
            st.write(f"**Prioritas:** {priority}")
            
            # AI-detected keywords
            keywords = classification_result.get('keywords_found', [])
            if keywords:
                st.write("**Kata Kunci Terdeteksi AI:**")
                for keyword in keywords:
                    st.write(f"• {keyword}")
            else:
                st.info("AI tidak mendeteksi kata kunci spesifik")
        
        with col2:
            st.subheader("🧠 AI Analysis")
            reasoning = classification_result.get('reasoning', 'Tidak ada penjelasan')
            st.write(f"**AI Reasoning:** {reasoning}")
            
            context_analysis = classification_result.get('context_analysis', 'Tidak ada analisis konteks')
            st.write(f"**Context Analysis:** {context_analysis}")
            
            # AI Confidence indicator with enhanced messaging
            if confidence >= 90:
                st.success("🎯 AI sangat yakin dengan klasifikasi ini")
            elif confidence >= 80:
                st.success("✅ AI yakin dengan klasifikasi ini")
            elif confidence >= 60:
                st.warning("⚠️ AI cukup yakin dengan klasifikasi ini")
            elif confidence >= 40:
                st.warning("❓ AI kurang yakin, mungkin perlu review manual")
            else:
                st.error("🚨 AI tidak yakin, sangat perlu review manual")
        
        # AI Performance insight
        with st.expander("📊 Analysis Performance Insight", expanded=False):
            st.write("**Kemampuan Rule-Based Analysis:**")
            st.write("✅ Cepat dan tidak memerlukan koneksi internet")
            st.write("✅ Konsisten untuk kata kunci yang jelas")
            st.write("✅ Mudah di-debug dan dijelaskan")
            st.write("✅ Tidak memerlukan API key atau biaya")
            st.write("✅ Reliable untuk kasus-kasus standar")
            
            if confidence >= 80:
                st.success("🌟 Analisis menunjukkan performa excellent untuk percakapan ini")
            elif confidence >= 60:
                st.info("📊 Analisis menunjukkan performa good untuk percakapan ini")
            else:
                st.warning("🔍 Analisis kesulitan menemukan kata kunci yang jelas, perlu review manual")
    
    else:
        error_msg = classification_result.get('error_message', 'Error tidak diketahui')
        st.error(f"❌ Klasifikasi gagal: {error_msg}")
        
        # Enhanced troubleshooting
        with st.expander("🔧 Troubleshooting", expanded=True):
            st.write("**Kemungkinan penyebab:**")
            st.write("1. 📋 Format transkrip tidak sesuai")
            st.write("2. 📝 Percakapan tidak mengandung kata kunci yang jelas")
            st.write("3. 🔍 Konten transkrip terlalu pendek atau ambigu")
            st.write("4. ❌ Error dalam pemrosesan teks")
            
            st.write("**Solusi cepat:**")
            st.write("1. Pastikan format transkrip sesuai (CS: / Customer:)")
            st.write("2. Tambahkan lebih banyak detail percakapan")
            st.write("3. Periksa apakah file terkorupsi")
            st.write("4. Coba dengan file transkrip lain")
            st.write("5. Restart aplikasi jika masih bermasalah")
    
    st.markdown("---")
    
    # Conversation Segmentation Section
    st.header("📝 Segmentasi Percakapan")
    
    # Display conversation segments
    try:
        with st.spinner("Menganalisis segmentasi percakapan..."):
            segments_result = display_conversation_segments(conversation_data)
        
        if segments_result['success']:
            st.success(f"✅ Percakapan berhasil disegmentasi ({segments_result['segmentation_coverage']:.1f}% coverage)")
            
            # Display segments in tabs
            segment_tabs = st.tabs(["🔰 Opening", "🎁 Offering", "🛠️ Problem Solving", "🔚 Closing"])
            
            segments = segments_result['segments']
            
            # Opening Tab
            with segment_tabs[0]:
                opening_data = segments['opening']
                st.subheader(f"🔰 {opening_data['title']}")
                st.write(f"**Deskripsi:** {opening_data['description']}")
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.metric("Jumlah Turn", opening_data['turn_count'])
                    st.write(f"**Speakers:** {', '.join(opening_data['speakers'])}")
                
                with col2:
                    st.write("**Elemen Kunci yang Harus Ada:**")
                    for element in opening_data['key_elements']:
                        st.write(f"• {element}")
                
                # Display actual conversation turns
                if opening_data['turns']:
                    st.write("**Percakapan Opening:**")
                    for i, turn in enumerate(opening_data['turns'], 1):
                        speaker_color = "🔵" if turn['speaker'] == 'Customer Service' else "🟢"
                        st.write(f"{speaker_color} **{turn['speaker']}:** {turn['text']}")
                else:
                    st.info("Tidak ada percakapan yang teridentifikasi sebagai Opening")
            
            # Offering Tab
            with segment_tabs[1]:
                offering_data = segments['offering']
                st.subheader(f"🎁 {offering_data['title']}")
                st.write(f"**Deskripsi:** {offering_data['description']}")
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.metric("Jumlah Turn", offering_data['turn_count'])
                    st.write(f"**Speakers:** {', '.join(offering_data['speakers'])}")
                
                with col2:
                    st.write("**Elemen Kunci yang Harus Ada:**")
                    for element in offering_data['key_elements']:
                        st.write(f"• {element}")
                
                # Display actual conversation turns
                if offering_data['turns']:
                    st.write("**Percakapan Offering:**")
                    for i, turn in enumerate(offering_data['turns'], 1):
                        speaker_color = "🔵" if turn['speaker'] == 'Customer Service' else "🟢"
                        st.write(f"{speaker_color} **{turn['speaker']}:** {turn['text']}")
                else:
                    st.info("Tidak ada percakapan yang teridentifikasi sebagai Offering")
            
            # Problem Solving Tab
            with segment_tabs[2]:
                ps_data = segments['problem_solving']
                st.subheader(f"🛠️ {ps_data['title']} ⭐ **PRIORITAS TERTINGGI**")
                st.write(f"**Deskripsi:** {ps_data['description']}")
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.metric("Jumlah Turn", ps_data['turn_count'])
                    st.write(f"**Speakers:** {', '.join(ps_data['speakers'])}")
                
                with col2:
                    st.write("**Elemen Kunci yang Harus Ada:**")
                    for element in ps_data['key_elements']:
                        st.write(f"• {element}")
                
                # Display actual conversation turns
                if ps_data['turns']:
                    st.write("**Percakapan Problem Solving:**")
                    for i, turn in enumerate(ps_data['turns'], 1):
                        speaker_color = "🔵" if turn['speaker'] == 'Customer Service' else "🟢"
                        st.write(f"{speaker_color} **{turn['speaker']}:** {turn['text']}")
                else:
                    st.info("Tidak ada percakapan yang teridentifikasi sebagai Problem Solving")
            
            # Closing Tab
            with segment_tabs[3]:
                closing_data = segments['closing']
                st.subheader(f"🔚 {closing_data['title']}")
                st.write(f"**Deskripsi:** {closing_data['description']}")
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.metric("Jumlah Turn", closing_data['turn_count'])
                    st.write(f"**Speakers:** {', '.join(closing_data['speakers'])}")
                
                with col2:
                    st.write("**Elemen Kunci yang Harus Ada:**")
                    for element in closing_data['key_elements']:
                        st.write(f"• {element}")
                
                # Display actual conversation turns
                if closing_data['turns']:
                    st.write("**Percakapan Closing:**")
                    for i, turn in enumerate(closing_data['turns'], 1):
                        speaker_color = "🔵" if turn['speaker'] == 'Customer Service' else "🟢"
                        st.write(f"{speaker_color} **{turn['speaker']}:** {turn['text']}")
                else:
                    st.info("Tidak ada percakapan yang teridentifikasi sebagai Closing")
            
            # Summary statistics
            st.write("---")
            st.subheader("📊 Ringkasan Segmentasi")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Opening", f"{segments['opening']['turn_count']} turns")
            with col2:
                st.metric("Offering", f"{segments['offering']['turn_count']} turns")
            with col3:
                st.metric("Problem Solving", f"{segments['problem_solving']['turn_count']} turns")
            with col4:
                st.metric("Closing", f"{segments['closing']['turn_count']} turns")
            
            # Visualization of segment distribution
            segment_names = ['Opening', 'Offering', 'Problem Solving', 'Closing']
            segment_counts = [
                segments['opening']['turn_count'],
                segments['offering']['turn_count'], 
                segments['problem_solving']['turn_count'],
                segments['closing']['turn_count']
            ]
            
            import plotly.express as px
            fig = px.pie(
                values=segment_counts, 
                names=segment_names,
                title="Distribusi Turn per Segment Percakapan",
                color_discrete_sequence=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
            )
            st.plotly_chart(fig, width='stretch')
            
        else:
            st.error(f"❌ Gagal melakukan segmentasi: {segments_result['error']}")
    
    except Exception as e:
        st.error(f"❌ Error dalam segmentasi percakapan: {str(e)}")
        st.info("💡 Pastikan transkrip percakapan sudah dalam format yang benar")
    
    st.markdown("---")
    
    # Detailed Analysis Sections
    st.header("📋 Analisis Detail per Aspek")
    
    # Create tabs for detailed analysis
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎯 Kepatuhan", "🤝 Kesopanan", "❤️ Empati", "😊 Sentimen", "💬 Dinamika"])
    
    with tab1:
        st.subheader("📋 Analisis Kepatuhan Protokol")
        
        # Compliance metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            overall_score = compliance_result.get('overall_score', compliance_result.get('total_score', 0))
            st.metric("Skor Kepatuhan", f"{overall_score:.1f}%")
        with col2:
            components_met = compliance_result.get('components_met', 0)
            total_components = compliance_result.get('total_components', 0)
            st.metric("Komponen Terpenuhi", f"{components_met}/{total_components}")
        with col3:
            compliance_level = compliance_result.get('compliance_level', 'N/A')
            st.metric("Tingkat Kepatuhan", compliance_level)
        
        # Component details with detailed breakdown
        st.write("---")
        st.subheader("📊 Detail Komponen Kepatuhan")
        
        components = compliance_result.get('components', {})
        weights = compliance_result.get('weights', {})
        
        if components:
            # 1. OPENING (15%)
            if 'opening' in components:
                opening_data = components['opening']
                with st.expander(f"🔰 **OPENING** ({weights.get('opening', 0)*100:.0f}% dari total)", expanded=True):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        status = "✅" if opening_data.get('met', False) else "❌"
                        score = opening_data.get('score', 0)
                        level = opening_data.get('level', 'N/A')
                        st.metric("Skor Opening", f"{score*100:.1f}%")
                        st.write(f"**Status:** {status} {level}")
                    
                    with col2:
                        st.write("**Struktur Pembobotan:**")
                        st.write("• Greeting (35%): Salam pembuka")
                        st.write("• Perkenalan Diri (20%): Nama & perusahaan")
                        st.write("• Identifikasi Masalah (45%): Menanyakan keperluan")
                        
                        elements_found = opening_data.get('elements_found', [])
                        missing_elements = opening_data.get('missing_elements', [])
                        evidence_details = opening_data.get('evidence_details', {})
                        
                        st.write("**Elemen yang Ditemukan:**")
                        if elements_found:
                            for element in elements_found:
                                element_name = element.replace('_', ' ').title()
                                weight = ""
                                if element == 'greeting':
                                    weight = " (35%)"
                                elif element == 'perkenalan':
                                    weight = " (20%)"
                                elif element == 'identifikasi_masalah':
                                    weight = " (45%)"
                                st.success(f"✅ {element_name}{weight}")
                                
                                # Show evidence if available
                                if element in evidence_details:
                                    st.write(f"   💬 *\"{evidence_details[element]}\"*")
                        
                        if missing_elements:
                            st.write("**Elemen yang Hilang:**")
                            for element in missing_elements:
                                element_name = element.replace('_', ' ').title()
                                weight = ""
                                if element == 'greeting':
                                    weight = " (35%)"
                                elif element == 'perkenalan':
                                    weight = " (20%)"
                                elif element == 'identifikasi_masalah':
                                    weight = " (45%)"
                                st.error(f"❌ {element_name}{weight}")
                        
                        details = opening_data.get('details', '')
                        if details:
                            st.info(f"📝 **Summary:** {details}")

            # 2. OFFERING (20%)
            if 'offering' in components:
                offering_data = components['offering']
                with st.expander(f"🎁 **OFFERING** ({weights.get('offering', 0)*100:.0f}% dari total)", expanded=True):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        status = "✅" if offering_data.get('met', False) else "❌"
                        score = offering_data.get('score', 0)
                        level = offering_data.get('level', 'N/A')
                        st.metric("Skor Offering", f"{score*100:.1f}%")
                        st.write(f"**Status:** {status} {level}")
                    
                    with col2:
                        st.write("**Struktur Pembobotan:**")
                        st.write("• Penawaran Relevan (40%): Sesuai konteks & kebutuhan")
                        st.write("• Penawaran Sopan (35%): Bahasa yang santun")  
                        st.write("• Penawaran Komprehensif (25%): Detail & alternatif")
                        
                        # Ambil data elemen dari AI analysis
                        evidence_details = offering_data.get('evidence_details', {})
                        offering_count = offering_data.get('offering_count', 0)
                        has_offering = offering_data.get('has_offering', False)
                        
                        # Tentukan elemen yang ditemukan berdasarkan evidence_details dari AI
                        found_elements = []
                        missing_elements = []
                        
                        # Cek setiap elemen berdasarkan evidence_details
                        all_elements = ['penawaran_relevan', 'penawaran_sopan', 'penawaran_komprehensif']
                        
                        for element in all_elements:
                            if element in evidence_details and evidence_details[element]:
                                found_elements.append(element)
                            else:
                                missing_elements.append(element)
                        
                        # Fallback jika evidence_details kosong, gunakan data lama
                        if not evidence_details:
                            if offering_count > 0:
                                found_elements.append('penawaran_relevan')
                            else:
                                missing_elements.append('penawaran_relevan')
                                
                            if offering_data.get('politeness_score', 0) > 0:
                                found_elements.append('penawaran_sopan')
                            else:
                                missing_elements.append('penawaran_sopan')
                                
                            if score > 0.4:  # Lower threshold for komprehensif
                                found_elements.append('penawaran_komprehensif')
                            else:
                                missing_elements.append('penawaran_komprehensif')
                        
                        st.write("**Elemen yang Ditemukan:**")
                        if found_elements:
                            for element in found_elements:
                                element_name = element.replace('_', ' ').title()
                                weight = ""
                                if element == 'penawaran_relevan':
                                    element_name = "Penawaran Relevan"
                                    weight = " (40%)"
                                elif element == 'penawaran_sopan':
                                    element_name = "Penawaran Sopan"
                                    weight = " (35%)"
                                elif element == 'penawaran_komprehensif':
                                    element_name = "Penawaran Komprehensif"
                                    weight = " (25%)"
                                st.success(f"✅ {element_name}{weight}")
                                
                                # Show evidence if available
                                evidence_text = None
                                
                                # Prioritas 1: evidence_details dari AI
                                if element in evidence_details and evidence_details[element]:
                                    evidence_text = evidence_details[element]
                                # Prioritas 2: fallback ke data lama
                                elif element == 'penawaran_relevan':
                                    offering_evidence = offering_data.get('offering_evidence', [])
                                    if offering_evidence and offering_evidence[0]:
                                        evidence_text = offering_evidence[0]
                                elif element == 'penawaran_sopan':
                                    politeness_evidence = offering_data.get('politeness_evidence', [])
                                    if politeness_evidence and politeness_evidence[0]:
                                        evidence_text = politeness_evidence[0]
                                elif element == 'penawaran_komprehensif':
                                    # Untuk komprehensif, coba ambil dari details atau summary
                                    details = offering_data.get('details', '')
                                    if 'comprehensive' in details.lower() or 'komprehensif' in details.lower() or 'detail' in details.lower():
                                        # Ekstrak bagian yang relevan dari details
                                        if 'Score:' in details:
                                            evidence_text = details.split('Score:')[0].strip()
                                        else:
                                            evidence_text = details
                                    elif score > 0.6:
                                        evidence_text = "Penawaran dievaluasi sebagai komprehensif berdasarkan konten dan struktur"
                                
                                # Tampilkan evidence jika ada
                                if evidence_text and evidence_text.strip():
                                    # Batasi panjang teks jika terlalu panjang
                                    if len(evidence_text) > 150:
                                        evidence_text = evidence_text[:147] + "..."
                                    st.write(f"   💬 *\"{evidence_text}\"*")
                        else:
                            st.write("*Tidak ada elemen penawaran yang terdeteksi*")
                        
                        if missing_elements:
                            st.write("**Elemen yang Hilang:**")
                            for element in missing_elements:
                                element_name = element.replace('_', ' ').title()
                                weight = ""
                                if element == 'penawaran_relevan':
                                    element_name = "Penawaran Relevan"
                                    weight = " (40%)"
                                elif element == 'penawaran_sopan':
                                    element_name = "Penawaran Sopan"
                                    weight = " (35%)"
                                elif element == 'penawaran_komprehensif':
                                    element_name = "Penawaran Komprehensif"
                                    weight = " (25%)"
                                st.error(f"❌ {element_name}{weight}")
                        
                        details = offering_data.get('details', '')
                        if details:
                            st.info(f"📝 **Summary:** {details}")
            
            # 3. PROBLEM SOLVING (45%) - Most Important
            if 'problem_solving' in components:
                ps_data = components['problem_solving']
                with st.expander(f"🛠️ **PROBLEM SOLVING** ({weights.get('problem_solving', 0)*100:.0f}% dari total) ⭐ **PRIORITAS TERTINGGI**", expanded=True):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        status = "✅" if ps_data.get('met', False) else "❌"
                        score = ps_data.get('score', 0)
                        level = ps_data.get('level', 'N/A')
                        st.metric("Skor Problem Solving", f"{score*100:.1f}%")
                        st.write(f"**Status:** {status} {level}")
                    
                    with col2:
                        st.write("**Struktur Pembobotan:**")
                        st.write("• Verifikasi Data (25%): Meminta & verifikasi data customer")
                        st.write("• Proses Layanan (50%): Investigasi & implementasi solusi")
                        st.write("• Konfirmasi (25%): Konfirmasi hasil & kepuasan customer")
                        
                        sub_components = ps_data.get('sub_components', {})
                        sub_weights = ps_data.get('sub_weights', {})
                        
                        st.write("**Sub-Komponen yang Ditemukan:**")
                        
                        if sub_components:
                            # Verifikasi Data (25%)
                            if 'verification' in sub_components:
                                verif_data = sub_components['verification']
                                weight = sub_weights.get('verification', 0) * 100
                                verif_score = verif_data.get('score', 0)
                                verif_status = "✅" if verif_score >= 0.6 else "❌"
                                st.write(f"{verif_status} **Verifikasi Data ({weight:.0f}%): {verif_score*100:.1f}%**")
                                st.write(f"   - Kualitas: {verif_data.get('quality', 'N/A')}")
                                
                                # Show verification evidence
                                verif_evidence = verif_data.get('evidence_details', {})
                                if verif_evidence:
                                    for element, evidence in verif_evidence.items():
                                        if evidence and evidence != 'Evidence not provided':
                                            element_name = element.replace('_', ' ').title()
                                            st.write(f"   💬 *{element_name}: \"{evidence}\"*")
                            
                            # Proses Layanan (50%)
                            if 'service_process' in sub_components:
                                service_data = sub_components['service_process']
                                weight = sub_weights.get('service_process', 0) * 100
                                service_score = service_data.get('score', 0)
                                service_status = "✅" if service_score >= 0.6 else "❌"
                                st.write(f"{service_status} **Proses Layanan ({weight:.0f}%): {service_score*100:.1f}%**")
                                st.write(f"   - Kualitas: {service_data.get('quality', 'N/A')}")
                                
                                # Show service process evidence
                                service_evidence = service_data.get('evidence_details', {})
                                if service_evidence:
                                    for element, evidence in service_evidence.items():
                                        if evidence and evidence != 'Evidence not provided':
                                            element_name = element.replace('_', ' ').title()
                                            st.write(f"   💬 *{element_name}: \"{evidence}\"*")
                            
                            # Konfirmasi (25%)
                            if 'confirmation' in sub_components:
                                conf_data = sub_components['confirmation']
                                weight = sub_weights.get('confirmation', 0) * 100
                                conf_score = conf_data.get('score', 0)
                                conf_status = "✅" if conf_score >= 0.6 else "❌"
                                st.write(f"{conf_status} **Konfirmasi ({weight:.0f}%): {conf_score*100:.1f}%**")
                                st.write(f"   - Kualitas: {conf_data.get('quality', 'N/A')}")
                                
                                # Show confirmation evidence
                                conf_evidence = conf_data.get('evidence_details', {})
                                if conf_evidence:
                                    for element, evidence in conf_evidence.items():
                                        if evidence and evidence != 'Evidence not provided':
                                            element_name = element.replace('_', ' ').title()
                                            st.write(f"   💬 *{element_name}: \"{evidence}\"*")
                        
                        details = ps_data.get('details', '')
                        if details:
                            st.info(f"📝 **Summary:** {details}")
            
            # 4. CLOSING (20%)
            if 'closing' in components:
                closing_data = components['closing']
                with st.expander(f"🔚 **CLOSING** ({weights.get('closing', 0)*100:.0f}% dari total)", expanded=True):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        status = "✅" if closing_data.get('met', False) else "❌"
                        score = closing_data.get('score', 0)
                        level = closing_data.get('level', 'N/A')
                        st.metric("Skor Closing", f"{score*100:.1f}%")
                        st.write(f"**Status:** {status} {level}")
                    
                    with col2:
                        st.write("**Struktur Pembobotan (Seimbang):**")
                        st.write("• Edukasi Digital (33%): Tips & pencegahan")
                        st.write("• Edukasi Tukar POIN (33%): Reward POIN")
                        st.write("• Edukasi tNPS (34%): Permohonan feedback")
                        
                        elements_found = closing_data.get('elements_found', [])
                        missing_elements = closing_data.get('missing_elements', [])
                        evidence_details = closing_data.get('evidence_details', {})
                        
                        st.write("**Elemen yang Ditemukan:**")
                        if elements_found:
                            for element in elements_found:
                                element_name = element.replace('_', ' ').title()
                                if element == 'edukasi_digital':
                                    element_name = "Edukasi Digital (33%)"
                                elif element == 'edukasi_poin':
                                    element_name = "Edukasi Tukar POIN (33%)"
                                elif element == 'edukasi_tnps':
                                    element_name = "Edukasi tNPS (34%)"
                                st.success(f"✅ {element_name}")
                                
                                # Show evidence if available
                                if element in evidence_details:
                                    st.write(f"   💬 *\"{evidence_details[element]}\"*")
                        
                        if missing_elements:
                            st.write("**Elemen yang Hilang:**")
                            for element in missing_elements:
                                element_name = element.replace('_', ' ').title()
                                if element == 'edukasi_digital':
                                    element_name = "Edukasi Digital (33%)"
                                elif element == 'edukasi_poin':
                                    element_name = "Edukasi Tukar POIN (33%)"
                                elif element == 'edukasi_tnps':
                                    element_name = "Edukasi tNPS (34%)"
                                st.error(f"❌ {element_name}")
                        
                        details = closing_data.get('details', '')
                        if details:
                            st.info(f"📝 **Summary:** {details}")
        
        else:
            st.info("Detail komponen tidak tersedia")
        
        # Overall Recommendations
        recommendations = compliance_result.get('recommendations', [])
        if recommendations:
            st.write("---")
            st.subheader("💡 Rekomendasi Perbaikan")
            for i, rec in enumerate(recommendations, 1):
                if "PRIORITAS TINGGI" in rec:
                    st.error(f"🚨 **{i}.** {rec}")
                elif "OPENING" in rec:
                    st.warning(f"🔰 **{i}.** {rec}")
                elif "OFFERING" in rec:
                    st.info(f"🎁 **{i}.** {rec}")
                elif "PROBLEM SOLVING" in rec:
                    st.error(f"🛠️ **{i}.** {rec}")
                elif "CLOSING" in rec:
                    st.warning(f"🔚 **{i}.** {rec}")
                else:
                    st.write(f"💡 **{i}.** {rec}")
    
    with tab2:
        st.subheader("🤝 Analisis Kesopanan")
        st.caption("🔍 Powered by Advanced Rule-Based Analysis")
        
        # Check if politeness analysis was successful
        if not politeness_result:
            st.error("❌ Analisis kesopanan gagal - tidak ada data hasil")
            st.info("💡 Pastikan transkrip mengandung percakapan dari Customer Service")
            return
        
        # Check if there's an error message specifically
        message = politeness_result.get('message', '')
        total_stages = politeness_result.get('total_stages_analyzed', 0)
        
        # Only show error if no stages were analyzed or there's a real error
        if total_stages == 0 and 'tidak ada data' in message.lower():
            st.error(f"❌ {message}")
            st.info("💡 Pastikan transkrip mengandung percakapan dari Customer Service")
            return
        
        # Display overall analysis info - success message
        if message and total_stages > 0:
            st.success(f"✅ {message}")
            
            # Show AI usage summary
            ai_usage_count = sum(1 for stage_data in politeness_result.get('stage_analysis', {}).values() 
                               if stage_data and stage_data.get('ai_analysis', False))
            if ai_usage_count > 0:
                st.info(f"🔍 {ai_usage_count} dari {total_stages} tahapan dianalisis dengan Rule-Based Analysis")
            else:
                st.info(f"📊 Semua analisis menggunakan rule-based method (AI tidak tersedia)")
        
        # Overall politeness score
        overall_result = politeness_result.get('overall_result', {})
        
        col1, col2, col3 = st.columns(3)
        with col1:
            score = overall_result.get('score', 0)
            politeness_level = overall_result.get('politeness_level', 'Tidak Tersedia')
            emoji = overall_result.get('politeness_emoji', '❓')
            st.metric("Skor Kesopanan Keseluruhan", f"{score:.1f}/3.0")
        with col2:
            st.metric("Tingkat Kesopanan", f"{emoji} {politeness_level}")
        with col3:
            stages_analyzed = politeness_result.get('total_stages_analyzed', 0)
            st.metric("Tahapan Dianalisis", f"{stages_analyzed}/4")
        
        st.markdown("---")
        
        # Stage-by-stage analysis
        st.subheader("📊 Penilaian Kesopanan per Tahapan")
        
        stage_analysis = politeness_result.get('stage_analysis', {})
        stage_scores = politeness_result.get('stage_scores', {})
        
        # Create tabs for each stage
        stage_tabs = st.tabs(["📋 Opening", "🎯 Offering", "🔧 Problem Solving", "👋 Closing"])
        
        stages = ['opening', 'offering', 'problem_solving', 'closing']
        stage_titles = ['Opening', 'Offering', 'Problem Solving', 'Closing']
        
        for i, (stage, title, tab) in enumerate(zip(stages, stage_titles, stage_tabs)):
            with tab:
                analysis = stage_analysis.get(stage)
                
                if analysis is None:
                    st.warning(f"⚠️ Data untuk tahapan {title} tidak ditemukan atau tidak cukup")
                    continue
                
                # Stage overview with AI indicator
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Skor Tahapan", f"{analysis['score']:.1f}/3.0")
                with col2:
                    st.metric("Tingkat", f"{analysis['emoji']} {analysis['level']}")
                with col3:
                    st.metric("Kriteria Terpenuhi", f"{analysis['total_criteria_met']}/{analysis['total_criteria']} ({analysis['percentage']:.1f}%)")
                with col4:
                    # AI Analysis indicator
                    if analysis.get('ai_analysis', False):
                        st.success("🔍 Rule-Based Analysis")
                    else:
                        st.info("📊 Rule-based")
                
                # Show AI insights if available
                if analysis.get('ai_analysis', False) and analysis.get('ai_insights'):
                    st.info(f"🤖 **AI Insights:** {analysis['ai_insights']}")
                elif empathy_result.get('ai_analysis'):
                    # Show general AI insight for the stage
                    st.info(f"🔍 **Rule-Based Analysis:** Tahapan {title} dianalisis berdasarkan kriteria empati yang telah ditentukan")
                
                st.markdown("---")
                
                # Detailed criteria checklist
                st.write("**📋 Detail Penilaian Kriteria:**")
                
                criteria_results = analysis.get('criteria_results', {})
                
                for criterion, result in criteria_results.items():
                    status_icon = "✅" if result['found'] else "❌"
                    status_text = "Terpenuhi" if result['found'] else "Tidak Terpenuhi"
                    
                    with st.expander(f"{status_icon} {result['description']} - {status_text}"):
                        if result['patterns_found']:
                            st.write(f"**Pola yang ditemukan:** {', '.join(result['patterns_found'])}")
                        else:
                            st.write("**Tidak ditemukan pola yang sesuai**")
                        
                        # Show AI reasoning if available
                        if analysis.get('ai_analysis', False) and result.get('ai_reason'):
                            st.write(f"🤖 **AI Reasoning:** {result['ai_reason']}")
                        
                        # Show score for this criterion
                        st.write(f"**Skor:** {result['score']}/1")
                
                # Show AI recommendations if available
                if analysis.get('ai_analysis', False) and analysis.get('recommendations'):
                    st.write("**💡 Rekomendasi AI untuk tahapan ini:**")
                    for i, rec in enumerate(analysis['recommendations'], 1):
                        st.write(f"{i}. {rec}")
        
        st.markdown("---")
        
        # Stage scores summary chart
        st.subheader("� Ringkasan Skor per Tahapan")
        
        if stage_scores:
            # Create bar chart for stage scores
            stages_display = [title.replace('_', ' ').title() for title in stages]
            scores_list = [stage_scores.get(stage, 0) for stage in stages]
            
            fig_stages = px.bar(
                x=stages_display,
                y=scores_list,
                title="Skor Kesopanan per Tahapan Percakapan",
                labels={'x': 'Tahapan', 'y': 'Skor (0-3)'},
                color=scores_list,
                color_continuous_scale='RdYlGn',
                text=scores_list
            )
            
            fig_stages.update_traces(texttemplate='%{text:.1f}', textposition='outside')
            fig_stages.update_layout(height=400, yaxis=dict(range=[0, 3.2]))
            st.plotly_chart(fig_stages, width='stretch')
            
            # Add interpretation
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**📊 Interpretasi Skor:**")
                st.write("• **2.5-3.0:** Sopan")
                st.write("• **1.5-2.4:** Cukup Sopan") 
                st.write("• **0.0-1.4:** Tidak Sopan")
            
            with col2:
                # Show best and worst stages
                if scores_list:
                    best_stage_idx = scores_list.index(max(scores_list))
                    worst_stage_idx = scores_list.index(min(scores_list))
                    
                    st.write("**🏆 Tahapan Terbaik:**")
                    st.success(f"{stages_display[best_stage_idx]} ({scores_list[best_stage_idx]:.1f})")
                    
                    st.write("**🎯 Tahapan Perlu Perbaikan:**")
                    st.error(f"{stages_display[worst_stage_idx]} ({scores_list[worst_stage_idx]:.1f})")
        
        # Recommendations based on stage analysis
        overall_result = politeness_result.get('overall_result', {})
        if 'recommendations' in overall_result and overall_result['recommendations']:
            st.subheader("💡 Rekomendasi Peningkatan Kesopanan")
            
            for i, rec in enumerate(overall_result['recommendations'], 1):
                if ":" in rec:
                    # Split stage and recommendation
                    stage_part, rec_part = rec.split(":", 1)
                    st.write(f"{i}. **{stage_part.strip()}:** {rec_part.strip()}")
                else:
                    st.write(f"{i}. {rec}")
        
        # Parameter penilaian reference
        with st.expander("📚 Referensi Parameter Penilaian Kesopanan"):
            st.markdown("""
            ### � Parameter Penilaian Kesopanan CS
            
            #### 1. **Opening**
            - **Greeting:** Mengucapkan salam sopan (Selamat pagi/siang/sore/malam)
            - **Panggilan Hormat:** Menggunakan panggilan hormat (Bapak/Ibu)  
            - **Perkenalan Diri:** Menyebutkan nama & posisi dengan jelas
            - **Kalimat Sopan:** Menggunakan kalimat sopan perkenalan
            - **Bantuan:** Menggunakan pertanyaan ramah untuk bantuan
            - **Hindari Kasar:** Menghindari kalimat kasar/terlalu singkat
            
            #### 2. **Offering**
            - **Bahasa Halus:** Menawarkan dengan bahasa halus ("Jika berkenan...")
            - **Relevan:** Penawaran sesuai kebutuhan customer
            - **Tidak Memaksa:** Ada opsi "boleh/opsional"
            
            #### 3. **Problem Solving**
            - **Izin Cek:** Mengawali dengan permintaan izin untuk cek data
            - **Permintaan Sopan:** Menyampaikan permintaan data dengan bahasa sopan
            - **Empati:** Menggunakan bahasa empatik
            - **Penjelasan Jelas:** Menjelaskan langkah dengan jelas & tenang
            - **Konfirmasi:** Mengonfirmasi hasil layanan dengan sopan
            - **Ruang Pertanyaan:** Menyediakan ruang untuk pertanyaan tambahan
            
            #### 4. **Closing**
            - **Edukasi Sopan:** Menyampaikan edukasi dengan bahasa persuasif sopan
            - **Tidak Memaksa:** Tidak memaksa customer untuk mengikuti
            - **Terima Kasih:** Mengucapkan terima kasih atas kerja sama
            - **Doa/Harapan:** Memberikan doa/harapan baik
            - **Salam Penutup:** Menutup percakapan dengan salam sopan
            
            **Format Penilaian:** Skor 1 (Tidak Sopan), 2 (Cukup Sopan), 3 (Sopan)
            """)
    
    with tab3:
        st.subheader("❤️ Analisis Empati")
        st.caption("🔍 Powered by Stage-Based Rule Analysis")
        
        # Check if empathy analysis was successful
        if not empathy_result:
            st.error("❌ Analisis empati gagal - tidak ada data hasil")
            st.info("💡 Pastikan transkrip mengandung percakapan dari Customer Service")
            return
        
        # Display overall analysis info
        message = empathy_result.get('message', '')
        total_stages = empathy_result.get('total_stages_analyzed', 0)
        
        if message and total_stages > 0:
            st.success(f"✅ {message}")
            
            # Show AI usage summary
            if empathy_result.get('ai_analysis'):
                st.info(f"🔍 Analisis empati menggunakan Rule-Based Analysis dengan 4 stage parameters")
            else:
                st.info(f"📊 Analisis menggunakan rule-based method (AI tidak tersedia)")
        
        # Overall empathy score
        overall_result = empathy_result.get('overall_result', {})
        
        col1, col2, col3 = st.columns(3)
        with col1:
            # Ambil skor dari overall_result (0-3), normalize ke 0-1
            score_raw = overall_result.get('score', 0)
            normalized_score = score_raw / 3.0 if score_raw > 0 else 0
            st.metric("Skor Empati Keseluruhan", f"{normalized_score:.2f}/1.0")
        with col2:
            if overall_result:
                empathy_level = overall_result.get('empathy_level', 'Tidak Tersedia')
                emoji = overall_result.get('empathy_emoji', '❓')
                st.metric("Skor Detail", f"{score_raw:.1f}/3.0")
                st.write(f"{emoji} **{empathy_level}**")
        with col3:
            stages_analyzed = empathy_result.get('total_stages_analyzed', 0)
            st.metric("Tahapan Dianalisis", f"{stages_analyzed}/4")
        
        st.markdown("---")
        
        # Stage-by-stage analysis
        st.subheader("📊 Penilaian Empati per Tahapan")
        
        stage_analysis = empathy_result.get('stage_analysis', {})
        
        # Create tabs for each stage
        empathy_stage_tabs = st.tabs(["📋 Opening", "🎯 Offering", "🔧 Problem Solving", "👋 Closing"])
        
        empathy_stages = ['opening', 'offering', 'problem_solving', 'closing']
        empathy_stage_titles = ['Opening', 'Offering', 'Problem Solving', 'Closing']
        
        for i, (stage, title, tab) in enumerate(zip(empathy_stages, empathy_stage_titles, empathy_stage_tabs)):
            with tab:
                analysis = stage_analysis.get(stage)
                
                if analysis is None:
                    st.info(f"❓ Tidak ada data analisis empati untuk tahapan {title}")
                    continue
                
                # Define criteria for each stage - SESUAI dengan AI analysis
                stage_criteria = {
                    'opening': {
                        'greeting': 'Greeting - Menyapa dengan ramah & sopan',
                        'perkenalan_diri': 'Perkenalan Diri - Menyebutkan nama & posisi',
                        'identifikasi_masalah': 'Identifikasi Masalah - Pertanyaan terbuka & peduli'
                    },
                    'offering': {
                        'penawaran_relevan': 'Penawaran Relevan - Menghubungkan dengan kebutuhan customer'
                    },
                    'problem_solving': {
                        'verifikasi_data': 'Verifikasi Data - Permintaan izin sopan',
                        'proses_layanan': 'Proses Layanan - Bahasa empatik & penjelasan jelas',
                        'konfirmasi': 'Konfirmasi - Mengonfirmasi hasil dengan empatik'
                    },
                    'closing': {
                        'edukasi_digital': 'Edukasi Digital - Menawarkan dengan persuasif ramah',
                        'edukasi_poin': 'Edukasi POIN - Menyampaikan dengan hangat',
                        'edukasi_tnps': 'Edukasi TNPS - Survey dengan sopan & empatik',
                        'ucapan_penutup': 'Ucapan Penutup - Terima kasih tulus & doa'
                    }
                }
                
                criteria_for_stage = stage_criteria.get(stage, {})
                
                # Ambil skor dan level dari analysis (dari AI atau rule-based)
                stage_score = analysis.get('score', 0)
                empathy_level = analysis.get('level', 'Tidak Tersedia')
                empathy_emoji = analysis.get('emoji', '❓')
                
                # Ambil informasi kriteria dari analysis
                criteria_met_list = analysis.get('criteria_met', [])
                if isinstance(criteria_met_list, list):
                    actual_criteria_met = len(criteria_met_list)
                elif isinstance(criteria_met_list, int):
                    actual_criteria_met = criteria_met_list
                else:
                    actual_criteria_met = analysis.get('criteria_met_count', 0)
                
                # PENTING: Gunakan jumlah KATEGORI dari stage_criteria, bukan total sub-criteria dari AI
                total_criteria = len(criteria_for_stage)
                
                # Build criteria_results untuk tampilan detail
                # Normalize criteria_met_list to lowercase for matching
                criteria_met_normalized = [c.lower().replace(' ', '_') for c in criteria_met_list] if isinstance(criteria_met_list, list) else []
                evidence_details = analysis.get('evidence_details', {})
                
                criteria_results = {}
                for criterion in criteria_for_stage.keys():
                    # Check with normalized key
                    is_met = criterion.lower() in criteria_met_normalized
                    
                    # Try to find evidence with multiple key variations
                    evidence = ''
                    for key_variant in [criterion, criterion.lower(), criterion.upper(), criterion.replace('_', ' ').title()]:
                        if key_variant in evidence_details:
                            evidence = evidence_details[key_variant]
                            break
                    
                    criteria_results[criterion] = {
                        'description': criteria_for_stage[criterion],
                        'found': is_met,
                        'evidence': evidence,
                        'score': 1 if is_met else 0
                    }
                
                # Stage overview dengan skor asli dari analysis
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(f"Skor {title}", f"{stage_score:.1f}/3.0")
                
                with col2:
                    st.metric("Tingkat Empati", f"{empathy_emoji} {empathy_level}")
                
                with col3:
                    percentage = (actual_criteria_met / total_criteria * 100) if total_criteria > 0 else 0
                    st.metric("Kriteria Terpenuhi", f"{actual_criteria_met}/{total_criteria} ({percentage:.1f}%)")
                
                with col4:
                    # AI Analysis indicator
                    if empathy_result.get('ai_analysis'):
                        st.success("🤖 AI Analysis")
                    else:
                        st.warning("📋 Rule-based")
                
                # Show detailed criteria analysis
                st.write("**📋 Detail Penilaian Kriteria Empati:**")
                
                # Display criteria in expandable sections (seperti kesopanan)
                for criterion, result in criteria_results.items():
                    status_icon = "✅" if result['found'] else "❌"
                    status_text = "Terpenuhi" if result['found'] else "Tidak Terpenuhi"
                    criterion_display = criterion.replace('_', ' ').title()
                    
                    with st.expander(f"{status_icon} {criterion_display} - {status_text}"):
                        st.write(f"**Deskripsi:** {result['description']}")
                        
                        if result['evidence']:
                            evidence_text = result['evidence']
                            if isinstance(evidence_text, str) and len(evidence_text) > 150:
                                evidence_text = evidence_text[:147] + "..."
                            st.write(f"**Evidence ditemukan:** *\"{evidence_text}\"*")
                        else:
                            st.write("**Evidence:** Tidak ditemukan bukti untuk kriteria ini")
                        
                        # Show AI reasoning if available
                        reasoning = analysis.get('reasoning', '')
                        if reasoning and empathy_result.get('ai_analysis'):
                            st.write(f"**🤖 AI Reasoning:** {reasoning}")
                        
                        # Show score for this criterion
                        st.write(f"**Skor:** {result['score']}/1")
                
                # Show AI recommendations if available (dipindah ke bawah)
                if analysis.get('ai_analysis', False) and analysis.get('recommendations'):
                    st.write("**💡 Rekomendasi AI untuk tahapan ini:**")
                    for i, rec in enumerate(analysis['recommendations'], 1):
                        st.write(f"{i}. {rec}")
                
                # Show stage summary if available
                stage_summary = analysis.get('summary', '')
                if stage_summary:
                    st.info(f"**📊 Ringkasan Tahapan:** {stage_summary}")
        
        st.markdown("---")
        
        # Stage scores summary chart
        st.subheader("📈 Ringkasan Skor per Tahapan")
        
        if stage_analysis:
            # Create bar chart for stage scores
            stages_display = [title.replace('_', ' ').title() for title in empathy_stages]
            scores_list = [stage_analysis.get(stage, {}).get('score', 0) for stage in empathy_stages]
            
            fig_empathy = px.bar(
                x=stages_display,
                y=scores_list,
                title="Skor Empati per Tahapan Percakapan",
                labels={'x': 'Tahapan', 'y': 'Skor (0-3)'},
                color=scores_list,
                color_continuous_scale='Reds',
                text=scores_list
            )
            
            fig_empathy.update_traces(texttemplate='%{text:.1f}', textposition='outside')
            fig_empathy.update_layout(height=400, yaxis=dict(range=[0, 3.2]))
            fig_empathy.update_traces(marker_color='lightcoral')
            st.plotly_chart(fig_empathy, width='stretch')
            
            # Add interpretation (mengikuti format kesopanan)
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**📊 Interpretasi Skor:**")
                st.write("• **2.5-3.0:** Sangat Empatik")
                st.write("• **1.5-2.4:** Cukup Empatik") 
                st.write("• **0.0-1.4:** Kurang Empatik")
            
            with col2:
                # Show best and worst stages (seperti kesopanan)
                if scores_list:
                    best_stage_idx = scores_list.index(max(scores_list))
                    worst_stage_idx = scores_list.index(min(scores_list))
                    
                    st.write("**🏆 Tahapan Terbaik:**")
                    st.success(f"{stages_display[best_stage_idx]} ({scores_list[best_stage_idx]:.1f})")
                    
                    st.write("**🎯 Tahapan Perlu Perbaikan:**")
                    st.error(f"{stages_display[worst_stage_idx]} ({scores_list[worst_stage_idx]:.1f})")
        
        # Recommendations based on stage analysis (mengikuti format kesopanan)
        overall_result = empathy_result.get('overall_result', {})
        if 'recommendations' in overall_result and overall_result['recommendations']:
            st.subheader("💡 Rekomendasi Peningkatan Empati")
            
            for i, rec in enumerate(overall_result['recommendations'], 1):
                if ":" in rec:
                    # Split stage and recommendation (seperti format kesopanan)
                    stage_part, rec_part = rec.split(":", 1)
                    st.write(f"{i}. **{stage_part.strip()}:** {rec_part.strip()}")
                elif "PRIORITAS TINGGI" in rec or "urgent" in rec.lower():
                    st.error(f"🚨 **{i}.** {rec}")
                elif "OPENING" in rec:
                    st.warning(f"📋 **{i}.** {rec}")
                elif "OFFERING" in rec:
                    st.info(f"🎯 **{i}.** {rec}")
                elif "PROBLEM SOLVING" in rec:
                    st.error(f"🔧 **{i}.** {rec}")
                elif "CLOSING" in rec:
                    st.warning(f"👋 **{i}.** {rec}")
                else:
                    st.write(f"💡 **{i}.** {rec}")
        
        # Parameter penilaian reference (mengikuti format kesopanan yang lebih lengkap)
        with st.expander("📚 Referensi Parameter Penilaian Empati"):
            st.markdown("""
            ### ❤️ Parameter Penilaian Empati CS
            
            #### 1. **Opening (20% awal percakapan)**
            - **Empathy Acknowledgment:** Mengakui dan menerima masalah customer dengan empati
                - Menggunakan kata-kata seperti "Saya mengerti", "Pasti tidak nyaman ya"
                - Menunjukkan pemahaman terhadap situasi customer
            - **Active Listening:** Menunjukkan mendengarkan dengan aktif
                - Mengulang atau merangkum apa yang disampaikan customer
                - Mengajukan pertanyaan klarifikasi yang tepat
            - **Emotional Support:** Memberikan dukungan emosional di awal
                - Menenangkan customer yang terlihat frustrasi
                - Memberikan assurance bahwa masalah akan diselesaikan
            
            #### 2. **Offering (20-80% tengah percakapan)**
            - **Empathy Acknowledgment:** Memahami kebutuhan customer dengan empati
                - Menunjukkan pemahaman terhadap preferensi customer
                - Mengakui kekhawatiran yang disampaikan
            - **Active Listening:** Mendengarkan preferensi dan kekhawatiran
                - Memperhatikan detail yang disampaikan customer
                - Merespons sesuai dengan kebutuhan yang diungkapkan
            - **Emotional Support:** Memberikan keyakinan dalam penawaran
                - Menjelaskan manfaat dengan cara yang meyakinkan
                - Memberikan alternatif jika ada keberatan
            
            #### 3. **Problem Solving (60-80% percakapan) ⭐ **PRIORITAS TERTINGGI**
            - **Empathy Acknowledgment:** Mengakui kesulitan dan frustrasi customer
                - Memvalidasi perasaan customer: "Saya paham frustrasi bapak/ibu"
                - Menunjukkan pengertian terhadap dampak masalah
            - **Active Listening:** Mendengarkan detail masalah dengan seksama
                - Meminta informasi tambahan dengan tepat
                - Tidak memotong pembicaraan customer
            - **Emotional Support:** Memberikan assurance selama proses
                - "Saya akan bantu sampai selesai"
                - Memberikan update progress secara berkala
            
            #### 4. **Closing (80-100% akhir percakapan)**
            - **Empathy Acknowledgment:** Memastikan customer merasa dihargai
                - Mengucapkan terima kasih atas kesabaran customer
                - Mengakui kerja sama yang baik
            - **Active Listening:** Konfirmasi pemahaman hasil layanan
                - Memastikan customer memahami solusi yang diberikan
                - Menanyakan apakah ada pertanyaan tambahan
            - **Emotional Support:** Memberikan rasa aman di akhir
                - Memberikan kontak untuk bantuan lebih lanjut
                - Berharap masalah tidak terulang lagi
            
            **🎯 Sistem Penilaian Empati:**
            - **Skor 3:** Sangat Empatik - semua kriteria terpenuhi dengan excellent
            - **Skor 2:** Cukup Empatik - sebagian besar kriteria terpenuhi dengan baik
            - **Skor 1:** Kurang Empatik - hanya beberapa kriteria terpenuhi
            - **Skor 0:** Tidak Empatik - tidak ada kriteria yang terpenuhi
            
            **📊 Bobot Penilaian per Tahapan:**
            - **Opening:** 20% - Penting untuk membangun rapport
            - **Offering:** 20% - Menunjukkan pemahaman kebutuhan
            - **Problem Solving:** 40% - Tahapan paling kritis ⭐
            - **Closing:** 20% - Memastikan kepuasan dan closure
            """)
            
            st.info("💡 **Catatan:** Setiap stage dievaluasi secara independen dengan kriteria yang disesuaikan dengan konteks tahapan percakapan. Problem Solving mendapat bobot tertinggi karena merupakan inti dari layanan customer service.")
    
    with tab4:
        st.subheader("😊 Analisis Sentimen & Emosi")
        
        # Show analysis method
        analysis_method = sentiment_result.get('analysis_method', 'Unknown')
        if analysis_method == "IndoBERT (Deep Learning)":
            st.caption("🤖 Analisis menggunakan **IndoBERT** - Model deep learning untuk pemahaman konteks mendalam")
            indobert_conf = sentiment_result.get('indobert_confidence')
            if indobert_conf:
                st.info(f"💡 Model confidence: {indobert_conf}% | IndoBERT dapat memahami konteks kalimat dan nuansa bahasa Indonesia dengan lebih akurat")
        else:
            st.caption("📋 Analisis menggunakan metode **Lexicon-based** - Pattern matching berbasis kamus kata")
        
        # Sentiment data sudah dianalisis di calculate_cs_performance_score()
        # Tidak perlu re-analisis di sini
        print(f"\n=== TAB4 SENTIMENT ===")
        print(f"  sentiment_result type: {type(sentiment_result)}")
        print(f"  sentiment_result length: {len(sentiment_result) if isinstance(sentiment_result, dict) else 0}")
        if isinstance(sentiment_result, dict) and sentiment_result:
            print(f"  Keys: {list(sentiment_result.keys())[:5]}...")
            print(f"  Sentiment Score: {sentiment_result.get('sentiment_score', 'N/A')}")
        print(f"==================================\n")
        
        # Pastikan sentiment_result minimal memiliki keys yang diperlukan
        if not sentiment_result:
            sentiment_result = {}
        
        # Set default values untuk keys yang mungkin hilang
        sentiment_result.setdefault('sentiment_score', 0)
        sentiment_result.setdefault('sentiment_label', '😐 Netral')
        sentiment_result.setdefault('overall_sentiment', 'Netral')
        sentiment_result.setdefault('confidence', 0)
        sentiment_result.setdefault('total_sentiment_words', 0)
        sentiment_result.setdefault('positive_words_found', [])
        sentiment_result.setdefault('negative_words_found', [])
        sentiment_result.setdefault('emotions_detected', [])
        sentiment_result.setdefault('speaker_sentiment', {})
        sentiment_result.setdefault('turn_by_turn_sentiment', [])
        sentiment_result.setdefault('conversation_stages', {})
        
        # Import untuk fungsi statistik
        sentiment_stats = None
        try:
            from analysis.sentiment import get_sentiment_statistics
            # Dapatkan statistik sentiment
            sentiment_stats = get_sentiment_statistics(conversation_data)
            if not sentiment_stats or not isinstance(sentiment_stats, dict):
                sentiment_stats = None
        except Exception as e:
            # Jangan tampilkan error, gunakan None dan tampilkan data alternatif
            sentiment_stats = None
        
        # Debug: Show if sentiment_result has data
        if st.checkbox("🔍 Debug Sentiment Data", value=False):
            st.write("**Sentiment Result Type:**", type(sentiment_result))
            st.write("**Sentiment Result Length:**", len(sentiment_result) if sentiment_result else 0)
            st.write("**Sentiment Result Keys:**", list(sentiment_result.keys()) if sentiment_result else "No data")
            st.write("**Sentiment Score:**", sentiment_result.get('sentiment_score', 'N/A'))
            st.write("**Turn by Turn Count:**", len(sentiment_result.get('turn_by_turn_sentiment', [])))
            with st.expander("Full Sentiment Data"):
                st.json(sentiment_result)
        
        # Overall sentiment metrics
        st.subheader("📊 Ringkasan Sentimen Keseluruhan")
        
        # Tampilkan skor sentimen dalam gauge
        sentiment_score = sentiment_result.get('sentiment_score', 0)
        sentiment_label = sentiment_result.get('sentiment_label', '😐 Netral')
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Sentimen Umum", sentiment_label)
            st.metric("Skor Sentimen", f"{sentiment_score:.2f}")
        with col2:
            confidence = sentiment_result.get('confidence', 0)
            st.metric("Kepercayaan", f"{confidence:.1f}%")
            total_words = sentiment_result.get('total_sentiment_words', 0)
            st.metric("Total Kata Sentiment", total_words)
        with col3:
            if sentiment_stats:
                st.metric("Turn Positif", f"{sentiment_stats.get('positive_turns', 0)} ({sentiment_stats.get('positive_percentage', 0):.1f}%)")
                st.metric("Turn Negatif", f"{sentiment_stats.get('negative_turns', 0)} ({sentiment_stats.get('negative_percentage', 0):.1f}%)")
            else:
                st.metric("Turn Positif", "0 (0.0%)")
                st.metric("Turn Negatif", "0 (0.0%)")
        with col4:
            if sentiment_stats:
                st.metric("CS Avg Sentiment", f"{sentiment_stats.get('cs_average_sentiment', 0):.2f}")
                st.metric("Customer Avg Sentiment", f"{sentiment_stats.get('customer_average_sentiment', 0):.2f}")
            else:
                st.metric("CS Avg Sentiment", "0.00")
                st.metric("Customer Avg Sentiment", "0.00")
        
        # Visualisasi skor sentimen
        st.markdown("---")
        st.subheader("📈 Visualisasi Skor Sentimen")
        
        # Gauge chart untuk skor sentimen
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=sentiment_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Skor Sentimen", 'font': {'size': 24}},
            delta={'reference': 0, 'increasing': {'color': "green"}, 'decreasing': {'color': "red"}},
            gauge={
                'axis': {'range': [-3, 3], 'tickwidth': 1, 'tickcolor': "darkblue"},
                'bar': {'color': "darkblue"},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [-3, -1], 'color': '#ffcccc'},
                    {'range': [-1, 1], 'color': '#ffffcc'},
                    {'range': [1, 3], 'color': '#ccffcc'}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': sentiment_score
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, width='stretch')
        
        # Kata-kata sentimen yang ditemukan
        col1, col2 = st.columns(2)
        with col1:
            positive_words = sentiment_result.get('positive_words_found', [])
            if positive_words:
                st.success(f"✅ **Kata Positif Ditemukan:** {len(positive_words)}")
                st.write(", ".join(positive_words[:10]))
            else:
                st.info("Tidak ada kata positif terdeteksi")
        with col2:
            negative_words = sentiment_result.get('negative_words_found', [])
            if negative_words:
                st.error(f"❌ **Kata Negatif Ditemukan:** {len(negative_words)}")
                st.write(", ".join(negative_words[:10]))
            else:
                st.info("Tidak ada kata negatif terdeteksi")
        
        st.markdown("---")
        
        # Analisis per tahapan percakapan
        st.subheader("🎭 Sentimen per Tahapan Percakapan")
        
        conversation_stages = sentiment_result.get('conversation_stages', {})
        if not conversation_stages or len(conversation_stages) == 0:
            st.info("💡 Data sentimen per tahapan sedang diproses. Analisis per tahapan akan muncul setelah segmentasi lengkap.")
            # Tampilkan setidaknya data overall
            if sentiment_result.get('sentiment_score') is not None:
                st.write(f"**Skor Sentiment Keseluruhan:** {sentiment_result.get('sentiment_score', 0):.2f}")
                st.write(f"**Status:** {sentiment_result.get('sentiment_label', 'N/A')}")
        else:
            # Create tabs untuk setiap tahapan
            stage_tabs = st.tabs(["🔰 Pembukaan", "🛠️ Problem Solving", "🔚 Penutupan"])
            
            stage_names = ['opening', 'problem_solving', 'closing']
            stage_titles = ['Pembukaan', 'Problem Solving', 'Penutupan']
            
            for i, (stage_name, title, tab) in enumerate(zip(stage_names, stage_titles, stage_tabs)):
                with tab:
                    stage_data = conversation_stages.get(stage_name, {})
                    
                    if not stage_data.get('turns'):
                        st.info(f"Tidak ada data untuk tahapan {title}")
                        continue
                    
                    # Stage metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Skor Rata-rata", f"{stage_data.get('average_sentiment_score', 0):.2f}")
                    with col2:
                        st.metric("Sentimen Gabungan", stage_data.get('sentiment_label', 'N/A'))
                    with col3:
                        st.metric("Jumlah Turn", stage_data.get('turn_count', 0))
                    with col4:
                        st.metric("Trend", stage_data.get('sentiment_trend', 'N/A'))
                    
                    # Detail analisis
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**📈 Skor Sentiment per Turn:**")
                        scores = stage_data.get('sentiment_scores', [])
                        if scores:
                            # Chart sentiment progression
                            fig = go.Figure()
                            fig.add_trace(go.Scatter(
                                x=list(range(1, len(scores) + 1)),
                                y=scores,
                                mode='lines+markers',
                                name='Sentiment Score',
                                line=dict(color='blue', width=2),
                                marker=dict(size=8)
                            ))
                            fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Netral")
                            fig.add_hline(y=0.5, line_dash="dot", line_color="green", annotation_text="Positif")
                            fig.add_hline(y=-0.5, line_dash="dot", line_color="red", annotation_text="Negatif")
                            fig.update_layout(
                                title=f"Perubahan Sentiment - {title}",
                                xaxis_title="Turn dalam Tahapan",
                                yaxis_title="Skor Sentiment",
                                height=300,
                                yaxis=dict(range=[-3, 3])
                            )
                            st.plotly_chart(fig, width='stretch')
                        else:
                            st.info("Tidak ada data skor sentiment")
                    
                    with col2:
                        # Kata-kata sentiment yang ditemukan
                        st.write("**💬 Kata-kata Sentiment:**")
                        positive_words = stage_data.get('positive_words', [])
                        negative_words = stage_data.get('negative_words', [])
                        
                        if positive_words:
                            st.success(f"**Positif:** {', '.join(positive_words[:5])}")
                        if negative_words:
                            st.error(f"**Negatif:** {', '.join(negative_words[:5])}")
                        
                        # Emosi yang terdeteksi
                        emotions = stage_data.get('dominant_emotions', [])
                        if emotions:
                            st.write("**🎭 Emosi Terdeteksi:**")
                            for emotion in emotions[:3]:
                                st.write(f"• {emotion.title()}")
                        else:
                            st.info("Tidak ada emosi spesifik yang terdeteksi")
                    
                    # Detail percakapan dengan sentiment
                    with st.expander(f"💬 Detail Percakapan {title}", expanded=False):
                        turns = stage_data.get('turns', [])
                        for i, turn in enumerate(turns):
                            # Analisis sentiment untuk turn ini
                            turn_sentiment = analyze_sentiment(turn['text'])
                            score = turn_sentiment['sentiment_score']
                            label = turn_sentiment['sentiment_label']
                            
                            # Tentukan warna berdasarkan sentiment
                            if score > 0.5:
                                sentiment_color = "🟢"
                            elif score < -0.5:
                                sentiment_color = "🔴"
                            else:
                                sentiment_color = "🟡"
                            
                            st.write(f"{sentiment_color} **{turn['speaker']}** ({label}, {score:.2f})")
                            st.write(f"*\"{turn['text']}\"*")
                            st.write("---")
        
        st.markdown("---")
        
        # Analisis Turn-by-Turn Detail
        st.subheader("🔄 Analisis Turn-by-Turn")
        
        turn_by_turn = sentiment_result.get('turn_by_turn_sentiment', [])
        if not turn_by_turn or len(turn_by_turn) == 0:
            st.info("💡 Data turn-by-turn sentiment tidak tersedia. Ini mungkin karena analisis belum lengkap.")
            st.write("**Jumlah turn dalam percakapan:**", len(conversation_data))
        else:
            # Opsi tampilan
            col1, col2 = st.columns([2, 1])
            with col1:
                show_all_turns = st.checkbox("Tampilkan semua turn", value=False)
                filter_sentiment = st.selectbox(
                    "Filter berdasarkan sentiment:",
                    ["Semua", "Positif saja", "Negatif saja", "Netral saja"]
                )
            with col2:
                st.metric("Total Turn", len(turn_by_turn))
            
            # Filter data berdasarkan pilihan
            filtered_turns = turn_by_turn.copy()
            if filter_sentiment == "Positif saja":
                filtered_turns = [turn for turn in turn_by_turn if turn['sentiment_score'] > 0.5]
            elif filter_sentiment == "Negatif saja":
                filtered_turns = [turn for turn in turn_by_turn if turn['sentiment_score'] < -0.5]
            elif filter_sentiment == "Netral saja":
                filtered_turns = [turn for turn in turn_by_turn if -0.5 <= turn['sentiment_score'] <= 0.5]
            
            # Limit tampilan jika tidak show all
            if not show_all_turns:
                filtered_turns = filtered_turns[:10]
            
            # Tampilkan data
            if filtered_turns:
                for turn in filtered_turns:
                    col1, col2, col3, col4 = st.columns([1, 2, 6, 1])
                    
                    with col1:
                        st.write(f"**#{turn['turn_number']}**")
                    with col2:
                        speaker_emoji = "🔵" if 'CS' in turn['speaker'] or 'Customer Service' in turn['speaker'] else "🟢"
                        st.write(f"{speaker_emoji} **{turn['speaker']}**")
                    with col3:
                        st.write(f"*\"{turn['text']}\"*")
                    with col4:
                        # Sentiment badge
                        score = turn['sentiment_score']
                        if score > 0.5:
                            st.success(f"{score:.2f}")
                        elif score < -0.5:
                            st.error(f"{score:.2f}")
                        else:
                            st.info(f"{score:.2f}")
                    
                    # Tampilkan kata sentiment jika ada
                    if turn['positive_words'] or turn['negative_words']:
                        col1, col2, col3, col4 = st.columns([1, 2, 6, 1])
                        with col3:
                            sentiment_words = []
                            if turn['positive_words']:
                                sentiment_words.append(f"✅ {', '.join(turn['positive_words'][:3])}")
                            if turn['negative_words']:
                                sentiment_words.append(f"❌ {', '.join(turn['negative_words'][:3])}")
                            st.caption(" | ".join(sentiment_words))
                    
                    st.write("---")
            else:
                st.info(f"Tidak ada turn dengan filter '{filter_sentiment}'")
        
        # Sentiment Progression Chart
        st.subheader("📈 Grafik Perubahan Sentiment")
        
        if not turn_by_turn or len(turn_by_turn) == 0:
            st.info("💡 Data turn-by-turn sedang dianalisis. Grafik akan tersedia setelah analisis lengkap.")
            # Tampilkan informasi dasar setidaknya
            if conversation_data:
                st.write(f"**Total percakapan:** {len(conversation_data)} turn")
                st.write("Grafik perubahan sentiment akan muncul setelah data diproses.")
        else:
            scores = [turn['sentiment_score'] for turn in turn_by_turn]
            speakers = [turn['speaker'] for turn in turn_by_turn]
            turn_numbers = [turn['turn_number'] for turn in turn_by_turn]
            
            # Create interactive chart
            fig = go.Figure()
            
            # Add sentiment line
            fig.add_trace(go.Scatter(
                x=turn_numbers,
                y=scores,
                mode='lines+markers',
                name='Sentiment Score',
                line=dict(color='blue', width=2),
                marker=dict(
                    size=8,
                    color=['red' if 'Customer' in speaker and 'Service' not in speaker else 'blue' for speaker in speakers],
                    symbol=['circle' if 'Customer' in speaker and 'Service' not in speaker else 'square' for speaker in speakers]
                ),
                hovertemplate='<b>Turn %{x}</b><br>' +
                             'Sentiment: %{y:.2f}<br>' +
                             '<extra></extra>'
            ))
            
            # Add reference lines
            fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Netral")
            fig.add_hline(y=0.5, line_dash="dot", line_color="green", annotation_text="Positif")
            fig.add_hline(y=-0.5, line_dash="dot", line_color="red", annotation_text="Negatif")
            
            fig.update_layout(
                title="Perubahan Sentiment Sepanjang Percakapan",
                xaxis_title="Turn Percakapan",
                yaxis_title="Skor Sentiment",
                height=400,
                yaxis=dict(range=[-3, 3]),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )
            
            st.plotly_chart(fig, width='stretch')
            
            # Interpretasi
            with st.expander("📖 Interpretasi Grafik", expanded=False):
                st.write("""
                **Cara membaca grafik:**
                - **Garis biru**: Perubahan sentiment sepanjang percakapan
                - **Titik persegi (biru)**: Turn dari Customer Service  
                - **Titik lingkaran (merah)**: Turn dari Customer
                - **Garis hijau putus-putus**: Batas sentiment positif (+0.5)
                - **Garis merah putus-putus**: Batas sentiment negatif (-0.5)
                - **Garis abu-abu**: Sentiment netral (0.0)
                
                **Analisis ideal:**
                - Opening: Sentiment netral atau sedikit positif
                - Problem Solving: Mungkin turun kemudian naik (resolusi masalah)
                - Closing: Sentiment positif menunjukkan customer puas
                """)
        
        # Kesimpulan dan rekomendasi
        st.markdown("---")
        st.subheader("💡 Insight dan Rekomendasi Sentiment")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**🎯 Kekuatan Sentiment:**")
            if sentiment_stats:
                if sentiment_stats.get('positive_percentage', 0) > 60:
                    st.success("✅ Mayoritas percakapan memiliki sentiment positif")
                if sentiment_stats.get('cs_average_sentiment', 0) > 0.5:
                    st.success("✅ CS menunjukkan sentiment positif secara konsisten")
                
                # Highlight turn terbaik
                best_turn = sentiment_stats.get('most_positive_turn')
                if best_turn and best_turn['sentiment_score'] > 1:
                    st.success(f"🌟 **Turn terbaik** (#{best_turn['turn_number']}): {best_turn['sentiment_score']:.2f}")
                    st.write(f"*\"{best_turn['text']}\"*")
        
        with col2:
            st.write("**🔧 Area Perbaikan:**")
            if sentiment_stats:
                if sentiment_stats.get('negative_percentage', 0) > 20:
                    st.warning(f"⚠️ {sentiment_stats.get('negative_percentage', 0):.1f}% turn memiliki sentiment negatif")
                if sentiment_stats.get('customer_average_sentiment', 0) < -0.5:
                    st.error("🚨 Customer menunjukkan sentiment negatif dominan")
                
                # Highlight turn terburuk
                worst_turn = sentiment_stats.get('most_negative_turn')
                if worst_turn and worst_turn['sentiment_score'] < -1:
                    st.error(f"⚠️ **Turn perlu perhatian** (#{worst_turn['turn_number']}): {worst_turn['sentiment_score']:.2f}")
                    st.write(f"*\"{worst_turn['text']}\"*")
        
        # Additional insights berdasarkan conversation stages
        if conversation_stages:
            st.write("**📋 Insight per Tahapan:**")
            for stage_name, stage_data in conversation_stages.items():
                if stage_data.get('turns'):
                    stage_title = stage_data.get('title', stage_name.title())
                    avg_score = stage_data.get('average_sentiment_score', 0)
                    trend = stage_data.get('sentiment_trend', '')
                    
                    if avg_score > 0.5:
                        st.success(f"✅ **{stage_title}**: Sentiment positif ({avg_score:.2f}) {trend}")
                    elif avg_score < -0.5:
                        st.error(f"❌ **{stage_title}**: Sentiment negatif ({avg_score:.2f}) {trend}")
                    else:
                        st.info(f"📊 **{stage_title}**: Sentiment netral ({avg_score:.2f}) {trend}")
        
        # Emotion distribution (existing code)
        if 'emotions' in sentiment_result and sentiment_result['emotions']:
            st.markdown("---")
            st.subheader("🎭 Distribusi Emosi")
            emotions = list(sentiment_result['emotions'].keys())
            scores = list(sentiment_result['emotions'].values())
            
            fig = px.pie(values=scores, names=emotions, 
                        title="Distribusi Emosi Terdeteksi")
            st.plotly_chart(fig, width='stretch')
    
    with tab5:
        st.subheader("💬 Analisis Dinamika Percakapan")
        
        # Dynamics data sudah dianalisis di calculate_cs_performance_score()
        # Tidak perlu re-analisis di sini
        print(f"\n=== TAB5 DYNAMICS ===")
        print(f"  dynamics_result type: {type(dynamics_result)}")
        print(f"  dynamics_result length: {len(dynamics_result) if isinstance(dynamics_result, dict) else 0}")
        if isinstance(dynamics_result, dict) and dynamics_result:
            print(f"  Keys: {list(dynamics_result.keys())[:5]}...")
            print(f"  Dynamics Score: {dynamics_result.get('dynamics_score', 'N/A')}")
        print(f"==================================\n")
        
        # Pastikan dynamics_result minimal memiliki keys yang diperlukan
        if not dynamics_result:
            dynamics_result = {}
        
        # Set default values untuk keys yang mungkin hilang
        dynamics_result.setdefault('dynamics_score', 0)
        dynamics_result.setdefault('conversation_quality', 'N/A')
        dynamics_result.setdefault('turn_taking_count', 0)
        dynamics_result.setdefault('cs_turns', 0)
        dynamics_result.setdefault('customer_turns', 0)
        dynamics_result.setdefault('talk_listen_ratio', 0)
        dynamics_result.setdefault('cs_word_percentage', 0)
        dynamics_result.setdefault('customer_word_percentage', 0)
        dynamics_result.setdefault('cs_turn_percentage', 0)
        dynamics_result.setdefault('customer_turn_percentage', 0)
        dynamics_result.setdefault('duration_analysis', {})
        dynamics_result.setdefault('turn_patterns', {})
        dynamics_result.setdefault('response_analysis', {})
        dynamics_result.setdefault('interactivity_metrics', {})
        dynamics_result.setdefault('flow_analysis', {})
        dynamics_result.setdefault('recommendations', [])
        
        # Debug: Show if dynamics_result has data
        if st.checkbox("🔍 Debug Dynamics Data", value=False):
            st.write("**Dynamics Result Type:**", type(dynamics_result))
            st.write("**Dynamics Result Length:**", len(dynamics_result) if dynamics_result else 0)
            st.write("**Dynamics Result Keys:**", list(dynamics_result.keys()) if dynamics_result else "No data")
            st.write("**Dynamics Score:**", dynamics_result.get('dynamics_score', 'N/A'))
            st.write("**CS Turns:**", dynamics_result.get('cs_turns', 'N/A'))
            with st.expander("Full Dynamics Data"):
                st.json(dynamics_result)
        
        # Dynamics metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Skor Dinamika", f"{dynamics_result.get('dynamics_score', 0):.2f}/1.0")
            st.metric("Kualitas Percakapan", dynamics_result.get('conversation_quality', 'N/A'))
        with col2:
            st.metric("Total Turn", dynamics_result.get('turn_taking_count', 0))
            st.metric("Turn CS", dynamics_result.get('cs_turns', 0))
        with col3:
            st.metric("Turn Customer", dynamics_result.get('customer_turns', 0))
            st.metric("Rasio Bicara", f"{dynamics_result.get('talk_listen_ratio', 0):.2f}")
        with col4:
            st.metric("CS Talk %", f"{dynamics_result.get('cs_word_percentage', 0):.1f}%")
            st.metric("Customer Talk %", f"{dynamics_result.get('customer_word_percentage', 0):.1f}%")
        
        st.markdown("---")
        
        # Turn distribution visualization
        st.subheader("📊 Distribusi Turn Percakapan")
        
        cs_turns_count = dynamics_result.get('cs_turns', 0)
        customer_turns_count = dynamics_result.get('customer_turns', 0)
        
        if cs_turns_count > 0 or customer_turns_count > 0:
            fig = go.Figure(data=[go.Pie(
                labels=['CS', 'Customer'],
                values=[cs_turns_count, customer_turns_count],
                marker=dict(colors=['#1f77b4', '#ff7f0e']),
                hole=0.3
            )])
            fig.update_layout(title_text="Distribusi Turn per Speaker")
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("💡 Data distribusi turn sedang diproses. Grafik akan tersedia setelah analisis lengkap.")
            if conversation_data:
                st.write(f"**Total percakapan:** {len(conversation_data)} turn")
        
        # Response analysis
        st.markdown("---")
        st.subheader("⚡ Analisis Respon")
        
        response_analysis = dynamics_result.get('response_analysis', {})
        if response_analysis and any(response_analysis.values()):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Kualitas Respon Rata-rata", f"{response_analysis.get('avg_response_quality', 0):.2f}")
            with col2:
                st.metric("Respon Cepat", response_analysis.get('quick_responses', 0))
            with col3:
                st.metric("Respon Lambat", response_analysis.get('slow_responses', 0))
        else:
            st.info("💡 Data analisis respon akan tersedia setelah analisis pola percakapan lengkap.")
        
        # Interactivity metrics
        st.markdown("---")
        st.subheader("🔄 Metrik Interaktivitas")
        
        interactivity = dynamics_result.get('interactivity_metrics', {})
        if interactivity and any(interactivity.values()):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Skor Engagement", f"{interactivity.get('engagement_score', 0):.2f}")
            with col2:
                st.metric("Turn Bergantian", interactivity.get('alternating_turns', 0))
            with col3:
                st.metric("Dominasi", interactivity.get('dominance_level', 'N/A'))
        else:
            st.info("💡 Data metrik interaktivitas akan tersedia setelah analisis dinamika lengkap.")
        
        # Recommendations
        recommendations = dynamics_result.get('recommendations', [])
        if recommendations:
            st.subheader("💡 Rekomendasi Dinamika")
            for rec in recommendations:
                st.info(f"• {rec}")
    
    # Overall recommendations
    if 'recommendations' in performance_result:
        st.subheader("📋 Rekomendasi Umum")
        for rec in performance_result['recommendations'][:5]:
            st.info(f"💡 {rec}")
            
    # Export option
    st.markdown("---")
    if st.button("📊 Export Laporan", type="primary"):
        report_data = {
            'performance': performance_result,
            'compliance': compliance_result,
            'politeness': politeness_result,
            'empathy': empathy_result,
            'sentiment': sentiment_result,
            'dynamics': dynamics_result
        }
        st.json(report_data)
        st.markdown("---")
    
    # Conversation table
    st.header("📝 Detail Transkrip")
    display_conversation_table(conversation_data)

# --- Main Application Logic ---
if uploaded_file is not None:
    try:
        # Read file content
        transcript_content = uploaded_file.getvalue().decode("utf-8")
        
        # Parse transcript
        with st.spinner("Memproses transkrip..."):
            conversation_data = parse_transcript(transcript_content)
        
        if not conversation_data:
            st.error("❌ Gagal memproses transkrip. Pastikan format file sesuai dengan contoh yang diberikan.")
            st.info("💡 Coba gunakan format dengan 'CS:' dan 'Customer:' atau format dengan timestamp.")
        else:
            st.success(f"✅ Berhasil memproses {len(conversation_data)} segmen percakapan")
            display_dashboard(conversation_data)

    except Exception as e:
        st.error(f"❌ Terjadi kesalahan saat memproses file: {str(e)}")
        st.info("💡 Pastikan file yang diupload adalah file teks (.txt) dengan encoding UTF-8")

else:
    # Welcome screen
    st.info("👆 Silakan unggah file transkrip di sidebar untuk memulai analisis.")
    
    st.header("🎯 Tentang Aplikasi")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Metrik Analisis")
        st.write("""
        - **Kepatuhan & Kesesuaian (30%)**: Adherence terhadap protokol dan standar layanan
        - **Empati (25%)**: Mendeteksi kepedulian dan pemahaman CS terhadap customer
        - **Kesopanan (15%)**: Mengevaluasi tingkat kesantunan bahasa CS
        - **Sentimen & Emosi (15%)**: Menganalisis suasana emosional percakapan
        - **Dinamika (15%)**: Menganalisis pola interaksi dan turn-taking
        """)
        
        st.subheader("🏷️ Klasifikasi Percakapan")
        st.write("""
        - **Registrasi Kartu Baru**: Pendaftaran atau aktivasi kartu perdana
        - **Ganti Kartu Hilang/Rusak**: Penggantian kartu yang hilang atau rusak
        - **Upgrade Kartu 3G ke 4G/5G**: Migrasi teknologi kartu
        - **Selain Itu**: Masalah atau keperluan lainnya
        """)
    
    with col2:
        st.subheader("✨ Fitur Unggulan")
        st.write("""
        - **Multi-format Support**: Mendukung berbagai format transkrip
        - **Real-time Analysis**: Analisis cepat dengan visualisasi interaktif
        - **Intelligent Classification**: Klasifikasi otomatis menggunakan Rule-Based Analysis
        - **Actionable Insights**: Rekomendasi konkret untuk perbaikan
        - **Comprehensive Dashboard**: Overview lengkap performa CS
        """)
    
    st.subheader("🚀 Cara Penggunaan")
    st.write("""
    1. **Upload** file transkrip percakapan (.txt) di sidebar
    2. **Tunggu** proses analisis otomatis
    3. **Lihat** hasil analisis di dashboard
    4. **Terapkan** rekomendasi untuk meningkatkan performa CS
    """)
    
    st.info("💡 **Tips**: Untuk hasil terbaik, pastikan transkrip mencakup seluruh percakapan dari pembukaan hingga penutupan.")

def display_empathy_stage_detail(stage_name, stage_data):
    """Display detailed empathy analysis for a specific stage."""
    if not stage_data:
        st.write(f"**{stage_name}**: Tidak ada data analisis empati")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Skor {stage_name}**: {stage_data.get('score', 0):.1f}/3.0")
        st.write(f"**Level**: {stage_data.get('level', 'N/A')} {stage_data.get('emoji', '')}")
        
        # Display criteria information
        criteria_met = stage_data.get('criteria_met', 0)
        total_criteria = stage_data.get('total_criteria', 0)
        if total_criteria > 0:
            st.write(f"**Kriteria Terpenuhi**: {criteria_met}/{total_criteria} ({stage_data.get('percentage', 0):.1f}%)")
    
    with col2:
        # Display AI insights if available
        ai_insights = stage_data.get('ai_insights', '')
        if ai_insights:
            st.write("**AI Insights:**")
            st.write(ai_insights)
        
        # Display empathy highlights
        highlights = stage_data.get('empathy_highlights', [])
        if highlights:
            st.write("**Aspek Empati yang Baik:**")
            for highlight in highlights[:3]:  # Show max 3 highlights
                st.write(f"• {highlight}")
    
    # Display recommendations if available
    recommendations = stage_data.get('recommendations', [])
    if recommendations:
        st.write("**Rekomendasi:**")
        for rec in recommendations[:2]:  # Show max 2 recommendations
            st.write(f"💡 {rec}")
    
    # Display category analysis for AI results
    category_analysis = stage_data.get('category_analysis', {})
    if category_analysis:
        with st.expander(f"📋 Detail Kriteria {stage_name}", expanded=False):
            for category_key, category_data in category_analysis.items():
                category_name = category_data.get('name', category_key)
                st.write(f"**{category_name}:**")
                
                for criterion_data in category_data.get('criteria_scores', []):
                    score = criterion_data.get('score', 1)
                    criterion = criterion_data.get('criterion', '')
                    evidence = criterion_data.get('evidence', '')
                    reason = criterion_data.get('reason', '')
                    
                    score_emoji = "✅" if score >= 2 else "❌"
                    st.write(f"{score_emoji} {criterion} (Skor: {score}/3)")
                    if evidence:
                        st.write(f"   📝 Evidence: {evidence}")
                    if reason:
                        st.write(f"   💭 Alasan: {reason}")
                st.write("---")
