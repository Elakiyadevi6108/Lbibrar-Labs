import streamlit as st
import time
import json
import pandas as pd
import io
import urllib.parse
from fpdf import FPDF
from news_harvester import fetch_news, extract_article_data
from librarian_brain import filter_article, summarize_article, catalog_article
from prompts import FILTER_PROMPT, SUMMARIZATION_PROMPT, TAGGING_PROMPT, CATALOGING_PROMPT

# Page Config
st.set_page_config(
    page_title="Librar Labs | AI Librarian Hub",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def create_pdf(topic, articles_metadata):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Title
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt=f"Research Report: {topic}", ln=True, align='C')
    pdf.ln(10)
    
    for article in articles_metadata:
        # Article Title
        pdf.set_font("Arial", 'B', 12)
        pdf.multi_cell(0, 10, txt=article['title'].encode('latin-1', 'replace').decode('latin-1'))
        
        # Date & Source
        pdf.set_font("Arial", 'I', 10)
        pdf.cell(0, 5, txt=f"Published: {article['published']}", ln=True)
        pdf.cell(0, 5, txt=f"Source: {article['link']}", ln=True)
        pdf.ln(5)
        
        # Summary
        pdf.set_font("Arial", size=10)
        pdf.multi_cell(0, 7, txt=article['summary_text'].encode('latin-1', 'replace').decode('latin-1'))
        pdf.ln(10)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
        
    return bytes(pdf.output(dest='S'))

# Professional Clean CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        background-attachment: fixed;
    }
    
    /* Hero Section */
    .hero-section {
        background: white;
        border-radius: 12px;
        padding: 40px;
        margin-bottom: 30px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.05);
        text-align: center;
        border-top: 5px solid #1e3c72;
    }
    
    .hero-title {
        font-size: 2.5em;
        font-weight: 700;
        color: #1e3c72;
        margin-bottom: 10px;
    }
    
    .hero-subtitle {
        font-size: 1.2em;
        color: #2a5298;
        font-weight: 500;
        margin-bottom: 15px;
    }
    
    /* Feature Cards */
    .feature-card {
        background: white;
        border-radius: 10px;
        padding: 25px;
        margin: 15px 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border: 1px solid #eef2f7;
    }
    
    /* Catalog Badge Section */
    .catalog-container {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 15px;
        padding: 15px;
        background: #f8fbff;
        border-radius: 8px;
        border: 1px dashed #2a5298;
    }

    .catalog-item {
        font-size: 0.85em;
        padding: 4px 10px;
        background: white;
        border: 1px solid #d1d9e6;
        border-radius: 4px;
        color: #1e3c72;
        font-weight: 500;
    }

    .catalog-label {
        font-weight: 700;
        color: #2a5298;
        font-size: 0.8em;
        text-transform: uppercase;
        margin-bottom: 5px;
        width: 100%;
    }
    /* Colored Feature Cards */
    .card-purple {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
    }
    .card-teal {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white !important;
    }
    .card-blue {
        background: linear-gradient(135deg, #2193b0 0%, #6dd5ed 100%);
        color: white !important;
    }
    
    .feature-card.card-purple h4, .feature-card.card-purple p,
    .feature-card.card-teal h4, .feature-card.card-teal p,
    .feature-card.card-blue h4, .feature-card.card-blue p {
        color: white !important;
    }

    /* Quick Action Chips */
    .chip-container {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        justify-content: center;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.markdown("### 🗺️ Intelligence Context")
    
    preset_locations = sorted([
        "UAE - Abu Dhabi", "Nigeria - Abuja", "Ghana - Accra", "Ethiopia - Addis Ababa", "Algeria - Algiers", "Jordan - Amman", "Netherlands - Amsterdam", "Andorra - Andorra la Vella", "Turkey - Ankara", "Madagascar - Antananarivo", "Samoa - Apia", "Turkmenistan - Ashgabat", "Eritrea - Asmara", "Paraguay - Asuncion", "Greece - Athens",
        "Iraq - Baghdad", "Azerbaijan - Baku", "Mali - Bamako", "Brunei - Bandar Seri Begawan", "Thailand - Bangkok", "Central African Republic - Bangui", "Gambia - Banjul", "Saint Kitts and Nevis - Basseterre", "China - Beijing", "Lebanon - Beirut", "Serbia - Belgrade", "Belize - Belmopan", "Germany - Berlin", "Switzerland - Bern", "Kyrgyzstan - Bishkek", "Guinea-Bissau - Bissau", "Colombia - Bogota", "Brazil - Brasilia", "Slovakia - Bratislava", "Congo - Brazzaville", "Barbados - Bridgetown", "Belgium - Brussels", "Romania - Bucharest", "Hungary - Budapest", "Argentina - Buenos Aires", "Burundi - Bujumbura",
        "Egypt - Cairo", "Australia - Canberra", "Venezuela - Caracas", "Saint Lucia - Castries", "French Guiana - Cayenne", "Moldova - Chisinau", "Sri Lanka - Colombo", "Guinea - Conakry", "Denmark - Copenhagen",
        "Senegal - Dakar", "Syria - Damascus", "Bangladesh - Dhaka", "Timor-Leste - Dili", "Djibouti - Djibouti", "Tanzania - Dodoma", "Qatar - Doha", "Ireland - Dublin", "Tajikistan - Dushanbe",
        "Sierra Leone - Freetown", "Tuvalu - Funafuti",
        "Botswana - Gaborone", "Guyana - Georgetown", "Guatemala - Guatemala City",
        "Vietnam - Hanoi", "Zimbabwe - Harare", "Cuba - Havana", "Finland - Helsinki", "Solomon Islands - Honiara",
        "Pakistan - Islamabad",
        "Indonesia - Jakarta", "Israel - Jerusalem", "South Sudan - Juba",
        "Afghanistan - Kabul", "Uganda - Kampala", "Nepal - Kathmandu", "Sudan - Khartoum", "Rwanda - Kigali", "Jamaica - Kingston", "Saint Vincent and the Grenadines - Kingstown", "Congo - Kinshasa", "Kuwait - Kuwait City", "Ukraine - Kyiv",
        "Bolivia - La Paz", "Gabon - Libreville", "Malawi - Lilongwe", "Peru - Lima", "Portugal - Lisbon", "Slovenia - Ljubljana", "Togo - Lome", "UK - London", "Angola - Luanda", "Zambia - Lusaka", "Luxembourg - Luxembourg",
        "Spain - Madrid", "Marshall Islands - Majuro", "Equatorial Guinea - Malabo", "Maldives - Male", "Nicaragua - Managua", "Bahrain - Manama", "Philippines - Manila", "Mozambique - Maputo", "Lesotho - Maseru", "Swaziland - Mbabane", "Palau - Melekeok", "Mexico - Mexico City", "Belarus - Minsk", "Somalia - Mogadishu", "Monaco - Monaco", "Liberia - Monrovia", "Uruguay - Montevideo", "Comoros - Moroni", "Russia - Moscow", "Oman - Muscat",
        "Kenya - Nairobi", "Bahamas - Nassau", "Myanmar - Naypyidaw", "Chad - N'Djamena", "India - New Delhi", "Niger - Niamey", "Cyprus - Nicosia", "Mauritania - Nouakchott", "New Caledonia - Noumea", "Tonga - Nuku'alofa",
        "Norway - Oslo", "Canada - Ottawa", "Burkina Faso - Ouagadougou",
        "Micronesia - Palikir", "Panama - Panama City", "French Polynesia - Papeete", "Suriname - Paramaribo", "France - Paris", "Cambodia - Phnom Penh", "Montenegro - Podgorica", "Mauritius - Port Louis", "Papua New Guinea - Port Moresby", "Trinidad and Tobago - Port of Spain", "Haiti - Port-au-Prince", "Benin - Porto-Novo", "Czech Republic - Prague", "Cape Verde - Praia", "South Africa - Pretoria", "Kosovo - Pristina", "North Korea - Pyongyang",
        "Ecuador - Quito",
        "Morocco - Rabat", "Iceland - Reykjavik", "Latvia - Riga", "Saudi Arabia - Riyadh", "Italy - Rome", "Dominica - Roseau",
        "Grenada - Saint George's", "Antigua and Barbuda - Saint John's", "Costa Rica - San Jose", "San Marino - San Marino", "El Salvador - San Salvador", "Yemen - Sana'a", "Chile - Santiago", "Dominican Republic - Santo Domingo", "Sao Tome and Principe - Sao Tome", "Bosnia and Herzegovina - Sarajevo", "South Korea - Seoul", "Singapore - Singapore", "Macedonia - Skopje", "Bulgaria - Sofia", "Kiribati - South Tarawa", "Sri Lanka - Sri Jayawardenepura Kotte", "Jersey - Saint Helier", "Sweden - Stockholm", "Fiji - Suva",
        "Taiwan - Taipei", "Estonia - Tallinn", "Uzbekistan - Tashkent", "Georgia - Tbilisi", "Honduras - Tegucigalpa", "Iran - Tehran", "Bhutan - Thimphu", "Albania - Tirana", "Japan - Tokyo", "Libya - Tripoli", "Tunisia - Tunis",
        "Mongolia - Ulaanbaatar",
        "Liechtenstein - Vaduz", "Malta - Valletta", "Vatican City - Vatican City", "Seychelles - Victoria", "Austria - Vienna", "Laos - Vientiane", "Lithuania - Vilnius",
        "Poland - Warsaw", "USA - Washington DC", "New Zealand - Wellington", "Namibia - Windhoek",
        "Ivory Coast - Yamoussoukro", "Cameroon - Yaounde", "Armenia - Yerevan",
        "Croatia - Zagreb"
    ]) + ["Other..."]
    
    selected_loc = st.selectbox(
        "Select Research Region", 
        preset_locations, 
        index=None, 
        placeholder="--- Select a location ---"
    )
    
    if selected_loc == "Other...":
        location = st.text_input("Enter Custom City/Region", placeholder="e.g., San Francisco, Berlin")
    elif selected_loc:
        location = selected_loc
    else:
        location = None
    
    st.divider()
    st.markdown("### 🛠️ Research Settings")
    limit = st.slider("Volume of Intelligence (Articles)", 1, 10, 3)
    time_range = st.selectbox("Time Range", ["All Time", "Last 4 Hours", "Last 12 Hours", "Last 24 Hours", "Last 7 Days", "Last 30 Days"], index=3)

# Hero Section
st.markdown("""
<div class='hero-section'>
    <div class='hero-title'>📚 AI Librarian Automation</div>
    <div class='hero-subtitle'>Expert News Topic Research & Intelligent Cataloging</div>
    <p style='color: #5a6c7d; max-width: 800px; margin: 0 auto;'>
        Automating tedious research tasks using high-precision prompt engineering. 
        Transform long-form news into visuals-rich intelligence reports with automated cataloging.
    </p>
</div>
""", unsafe_allow_html=True)

# Quick Research Chips
trending_topics = ["Market Volatility", "AI Ethics", "Climate Tech", "Cybersecurity", "Space Economy"]
st.markdown("<p style='text-align: center; color: #5a6c7d; font-weight: 600; margin-bottom: 10px;'>🔥 Trending Research Topics</p>", unsafe_allow_html=True)
cols_chips = st.columns(len(trending_topics))
selected_topic = ""

for i, t in enumerate(trending_topics):
    if cols_chips[i].button(t, key=f"chip_{t}", use_container_width=True):
        selected_topic = t


tab1, tab2 = st.tabs(["🌍 World Intelligence", "📍 Local Intelligence"])

with tab1:
    st.markdown("<div class='feature-card' style='text-align: center;'><h3 style='color: #1e3c72;'>🌐 Global Intelligence Query</h3><p style='color: #5a6c7d;'>Research major international breakthroughs and trends</p></div>", unsafe_allow_html=True)
    topic_world = st.text_input("Global Research Topic", value=selected_topic if selected_topic else "", placeholder="e.g., Global Economy, Space Tech, AI Regulation", label_visibility="collapsed", key="world_query")
    run_btn_world = st.button("🚀 Execute Global Research", type="primary", use_container_width=True, key="world_btn")

with tab2:
    display_location = location if location else "your selected region"
    st.markdown(f"<div class='feature-card' style='text-align: center;'><h3 style='color: #1e3c72;'>🏘️ Local Intelligence Query</h3><p style='color: #5a6c7d;'>Research news specific to <b>{display_location}</b></p></div>", unsafe_allow_html=True)
    topic_local = st.text_input("Local Research Topic", placeholder=f"e.g., Local Politics, Community Events in {display_location}", label_visibility="collapsed", key="local_query")
    run_btn_local = st.button("🚀 Execute Local Research", type="primary", use_container_width=True, key="local_btn")

# Auto-trigger if chip clicked
if selected_topic:
    run_btn_world = True
    topic_to_run = selected_topic
    query_topic = selected_topic
    is_local = False
elif run_btn_world:
    topic_to_run = topic_world
    query_topic = topic_world
    is_local = False
elif run_btn_local:
    if not location:
        st.error("📍 Please enter a location in the sidebar for Local Research.")
        topic_to_run = None
    else:
        topic_to_run = topic_local
        query_topic = f"{topic_local} in {location}"
        is_local = True
else:
    topic_to_run = None

if topic_to_run and (not is_local or location):
    # Map time range to Google News query
    time_map = {
        "Last 4 Hours": " when:4h",
        "Last 12 Hours": " when:12h",
        "Last 24 Hours": " when:1d",
        "Last 7 Days": " when:7d",
        "Last 30 Days": " when:30d",
        "All Time": ""
    }
    topic_with_time = query_topic + time_map.get(time_range, "")
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.info(f"🔎 Librarian is fetching global sources for: {topic_to_run}...")
    articles = fetch_news(topic_with_time, limit=limit)
    
    if not articles:
        st.error("No relevant findings. Try a broader topic.")
    else:
        report_content = f"# Research Report: {topic_to_run}\n\n"
        excel_data = []
        pdf_metadata = []
        
        for i, article in enumerate(articles):
            progress = (i + 1) / len(articles)
            progress_bar.progress(progress)
            status_text.info(f"⚡ Researching ({i+1}/{len(articles)}): {article['title']}...")
            
            # 1. Fetch data (text + image + video)
            extracted_data = extract_article_data(article['link'])
            content = extracted_data["content"]
            lead_image = extracted_data["image"]
            lead_video = extracted_data["video"]
            
            if not content: continue

            relevance = filter_article(topic_to_run, article['title'], content[:1000], FILTER_PROMPT)
            if "RELEVANT" not in relevance.upper(): continue

            summary = summarize_article(topic_to_run, article['title'], content[:3000], SUMMARIZATION_PROMPT)
            
            # New Cataloging Logic
            catalog_raw = catalog_article(content[:3000], CATALOGING_PROMPT)
            catalog_output = ""
            catalog_data = None
            try:
                # Basic JSON cleanup for LLM hiccups
                start_idx = catalog_raw.find('{')
                end_idx = catalog_raw.rfind('}') + 1
                catalog_data = json.loads(catalog_raw[start_idx:end_idx])
                
                # Format catalog data for report
                catalog_output = "### 📂 Metadata\n"
                catalog_output += f"- **Key Entities:** {', '.join(catalog_data.get('key_entities', []))}\n"
                catalog_output += f"- **Crucial Dates:** {', '.join(catalog_data.get('crucial_dates', []))}\n"
                catalog_output += f"- **Key Figures:** {', '.join(catalog_data.get('key_figures', []))}\n"
                catalog_output += f"- **Stakeholders:** {', '.join(catalog_data.get('primary_stakeholders', []))}\n"
                catalog_output += f"- **Associated Locations:** {', '.join(catalog_data.get('associated_locations', []))}\n"
            except:
                pass

            # Store metadata for PDF
            pdf_metadata.append({
                "title": article['title'],
                "published": article['published'],
                "link": article['link'],
                "summary_text": summary
            })

            # Render Report Card
            with st.container():
                # Prepare YouTube search link as a backup/alternative
                yt_search_query = urllib.parse.quote(f"{article['title']} news")
                yt_search_url = f"https://www.youtube.com/results?search_query={yt_search_query}"
                
                st.markdown(f"""
                <div class='feature-card'>
                    <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;'>
                        <h3 style='color: #1e3c72; margin: 0;'>📰 {article['title']}</h3>
                        <span style='background: #eef2f7; padding: 4px 10px; border-radius: 4px; font-size: 0.8em; color: #5a6c7d; font-weight: 600;'>📅 {article['published']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Display Video if found
                if lead_video:
                    st.video(lead_video)
                
                st.markdown(f"""
                <div class='feature-card' style='margin-top: -20px; border-top-left-radius: 0; border-top-right-radius: 0;'>
                    <div style='margin-bottom: 20px;'>{summary}</div>
                    <div style='display: flex; gap: 10px;'>
                        <div style='flex: 1; background: #f1f4f9; padding: 10px; border-radius: 6px; border-left: 4px solid #1e3c72;'>
                            <span style='color: #5a6c7d; font-weight: 600; font-size: 0.8em;'>🔗 SOURCE: </span>
                            <a href='{article['link']}' target='_blank' style='color: #2a5298; font-weight: 500; text-decoration: none;'>Article</a>
                        </div>
                        <div style='flex: 1; background: #fff0f0; padding: 10px; border-radius: 6px; border-left: 4px solid #ff0000;'>
                            <span style='color: #7d5a5a; font-weight: 600; font-size: 0.8em;'>📺 VIDEO: </span>
                            <a href='{yt_search_url}' target='_blank' style='color: #ff0000; font-weight: 500; text-decoration: none;'>Search YouTube</a>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if catalog_data:
                    with st.expander("📂 Automated Cataloging Metadata"):
                        cols_meta = st.columns(2)
                        with cols_meta[0]:
                            st.write("**Key Entities:**")
                            st.write(", ".join(catalog_data.get('key_entities', [])))
                            st.write("**Crucial Dates:**")
                            st.write(", ".join(catalog_data.get('crucial_dates', [])))
                        with cols_meta[1]:
                            st.write("**Key Figures:**")
                            st.write(", ".join(catalog_data.get('key_figures', [])))
                            st.write("**Stakeholders:**")
                            st.write(", ".join(catalog_data.get('primary_stakeholders', [])))
            
            # Accumulate report content for Markdown
            report_content += f"## {article['title']}\n"
            report_content += f"**Published:** {article['published']}\n"
            report_content += f"**Source:** {article['link']}\n\n"
            report_content += f"{summary}\n\n"
            if catalog_output:
                report_content += f"{catalog_output}\n"
            report_content += "---\n\n"
            
            # Accumulate report content for Excel
            excel_data.append({
                "Title": article['title'],
                "Date": article['published'],
                "Link": article['link'],
                "Summary": summary,
                "Key Entities": ", ".join(catalog_data.get('key_entities', [])) if catalog_data else "",
                "Crucial Dates": ", ".join(catalog_data.get('crucial_dates', [])) if catalog_data else "",
                "Key Figures": ", ".join(catalog_data.get('key_figures', [])) if catalog_data else "",
                "Stakeholders": ", ".join(catalog_data.get('primary_stakeholders', [])) if catalog_data else "",
                "Locations": ", ".join(catalog_data.get('associated_locations', [])) if catalog_data else ""
            })
        
        status_text.success(f"✅ Research Automation Task Complete for '{topic_to_run}'")
        st.balloons()
        
        # Download Section
        st.divider()
        st.markdown("### 📥 Save Intelligence Report")
        
        dl_col1, dl_col2 = st.columns(2)
        
        with dl_col1:
            # Generate Excel Buffer
            df = pd.DataFrame(excel_data)
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
                df.to_excel(writer, index=False, sheet_name='Research Report')
                
                # Adjust column widths for better Excel readability
                worksheet = writer.sheets['Research Report']
                for i, col in enumerate(df.columns):
                    column_len = max(df[col].astype(str).str.len().max(), len(col)) + 2
                    worksheet.set_column(i, i, min(column_len, 50))
                    
            st.download_button(
                label="📊 Excel",
                data=buffer.getvalue(),
                file_name=f"report_{topic_to_run.replace(' ', '_')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        with dl_col2:
            # Generate PDF
            pdf_bytes = create_pdf(topic_to_run, pdf_metadata)
            st.download_button(
                label="🛡️ PDF",
                data=pdf_bytes,
                file_name=f"report_{topic_to_run.replace(' ', '_')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    # Feature Display for Persona
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("<div class='feature-card card-purple'><h4>🎯 Precision Filtering</h4><p>Uses expert prompts to discard noise and keep high-value research.</p></div>", unsafe_allow_html=True)
    with col2:
        st.markdown("<div class='feature-card card-teal'><h4>📋 Structured Cataloging</h4><p>Automates tedious metadata extraction for organizations, dates, and figures.</p></div>", unsafe_allow_html=True)
    with col3:
        st.markdown("<div class='feature-card card-blue'><h4>🧠 Deep Summaries</h4><p>Connects individual facts into professional-grade intelligence briefs.</p></div>", unsafe_allow_html=True)
