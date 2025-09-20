import streamlit as st
import requests
import json
from typing import Dict, List, Any
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Configure Streamlit page
st.set_page_config(
    page_title="Prescription Verification System",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .risk-high {
        background-color: #ffebee;
        border-left: 5px solid #f44336;
        padding: 1rem;
        border-radius: 5px;
    }
    .risk-moderate {
        background-color: #fff3e0;
        border-left: 5px solid #ff9800;
        padding: 1rem;
        border-radius: 5px;
    }
    .risk-low {
        background-color: #e8f5e8;
        border-left: 5px solid #4caf50;
        padding: 1rem;
        border-radius: 5px;
    }
    .drug-card {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #2196f3;
    }
    .interaction-major {
        background-color: #ffcdd2;
        border: 2px solid #f44336;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    }
    .interaction-moderate {
        background-color: #ffe0b2;
        border: 2px solid #ff9800;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Backend API configuration
API_BASE_URL = "http://localhost:8000"

class PrescriptionVerificationApp:
    def __init__(self):
        self.api_base = API_BASE_URL
    
    def call_api(self, endpoint: str, method: str = "GET", data: Dict = None) -> Dict:
        """Make API calls to the backend"""
        try:
            url = f"{self.api_base}{endpoint}"
            if method == "GET":
                response = requests.get(url, params=data or {})
            else:
                response = requests.post(url, json=data or {})
            
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"API Error: {response.status_code} - {response.text}")
                return {}
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend server. Please ensure the API server is running on http://localhost:8000")
            return {}
        except Exception as e:
            st.error(f"Error calling API: {str(e)}")
            return {}
    
    def render_header(self):
        """Render the main header"""
        st.markdown("""
        <div class="main-header">
            <h1>💊 Prescription Verification System</h1>
            <p>AI-powered drug interaction detection, dosage recommendations, and safety analysis</p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render the sidebar with patient information"""
        st.sidebar.header("👤 Patient Information")
        
        age = st.sidebar.number_input("Age", min_value=0, max_value=120, value=35, step=1)
        weight = st.sidebar.number_input("Weight (kg)", min_value=0.0, max_value=300.0, value=70.0, step=0.1)
        height = st.sidebar.number_input("Height (cm)", min_value=0.0, max_value=250.0, value=170.0, step=0.1)
        gender = st.sidebar.selectbox("Gender", ["", "Male", "Female", "Other"])
        
        st.sidebar.subheader("Medical History")
        medical_conditions = st.sidebar.text_area(
            "Medical Conditions (one per line)",
            placeholder="e.g.\nHypertension\nDiabetes Type 2\nKidney disease"
        ).strip()
        
        allergies = st.sidebar.text_area(
            "Known Allergies (one per line)",
            placeholder="e.g.\nPenicillin\nSulfa drugs\nShellfish"
        ).strip()
        
        current_medications = st.sidebar.text_area(
            "Current Medications (one per line)",
            placeholder="e.g.\nLisinopril 10mg\nMetformin 500mg\nAspirin 81mg"
        ).strip()
        
        return {
            "age": age,
            "weight": weight if weight > 0 else None,
            "height": height if height > 0 else None,
            "gender": gender.lower() if gender else None,
            "medical_conditions": [cond.strip() for cond in medical_conditions.split('\n') if cond.strip()],
            "allergies": [allergy.strip() for allergy in allergies.split('\n') if allergy.strip()],
            "current_medications": [med.strip() for med in current_medications.split('\n') if med.strip()]
        }
    
    def render_prescription_input(self):
        """Render prescription input section"""
        st.header("📋 Prescription Input")
        
        tab1, tab2 = st.tabs(["Manual Drug Entry", "Text Analysis"])
        
        medications = []
        raw_text = None
        
        with tab1:
            st.subheader("Enter Medications Manually")
            
            # Dynamic medication input
            if 'medication_count' not in st.session_state:
                st.session_state.medication_count = 1
            
            for i in range(st.session_state.medication_count):
                med = st.text_input(f"Medication {i+1}", key=f"med_{i}", placeholder="e.g., Aspirin 325mg daily")
                if med.strip():
                    medications.append(med.strip())
            
            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("➕ Add Another Medication"):
                    st.session_state.medication_count += 1
                    st.rerun()
            with col2:
                if st.button("➖ Remove Last") and st.session_state.medication_count > 1:
                    st.session_state.medication_count -= 1
                    st.rerun()
        
        with tab2:
            st.subheader("Extract from Prescription Text")
            raw_text = st.text_area(
                "Paste prescription text here:",
                height=200,
                placeholder="""Example:
Patient: John Doe, Age: 45
Rx:
1. Aspirin 81mg daily for cardiovascular protection
2. Lisinopril 10mg once daily for hypertension
3. Metformin 500mg twice daily with meals for diabetes
4. Take Warfarin 5mg daily, monitor INR weekly

Sig: Take as directed
Refills: 3"""
            )
            
            if raw_text and st.button("🔍 Extract Medications from Text"):
                with st.spinner("Extracting medication information..."):
                    result = self.call_api("/extract-drugs", "POST", {"text": raw_text})
                    
                    if result:
                        st.success(f"✅ Extracted {len(result.get('drug_names', []))} medications")
                        
                        if result.get('drug_names'):
                            st.subheader("Extracted Medications:")
                            for drug_data in result.get('extracted_drugs', []):
                                with st.expander(f"💊 {drug_data['name']}", expanded=True):
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        st.write(f"**Dosage:** {drug_data.get('dosage', 'Not specified')}")
                                        st.write(f"**Frequency:** {drug_data.get('frequency', 'Not specified')}")
                                    with col2:
                                        st.write(f"**Route:** {drug_data.get('route', 'Not specified')}")
                                        confidence = drug_data.get('confidence', 0)
                                        st.write(f"**Confidence:** {confidence:.2%}")
                                        if confidence < 0.5:
                                            st.warning("⚠️ Low confidence - please verify")
                            
                            medications.extend(result['drug_names'])
                        
                        if result.get('patient_info'):
                            st.subheader("Extracted Patient Information:")
                            patient_info = result['patient_info']
                            if patient_info.get('age'):
                                st.info(f"👤 Age: {patient_info['age']} years")
                            if patient_info.get('gender'):
                                st.info(f"👤 Gender: {patient_info['gender'].title()}")
        
        return medications, raw_text
    
    def render_verification_results(self, result: Dict):
        """Render prescription verification results"""
        if not result:
            return
        
        st.header("🔍 Verification Results")
        
        # Overall risk level
        risk_level = result.get('overall_risk_level', 'unknown')
        risk_colors = {
            'low': ('🟢', 'risk-low'),
            'moderate': ('🟡', 'risk-moderate'),
            'high': ('🔴', 'risk-high'),
            'critical': ('🚨', 'risk-high')
        }
        
        icon, css_class = risk_colors.get(risk_level, ('⚪', 'risk-low'))
        
        st.markdown(f"""
        <div class="{css_class}">
            <h3>{icon} Overall Risk Level: {risk_level.upper()}</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Safety Alerts
        safety_alerts = result.get('safety_alerts', [])
        if safety_alerts:
            st.subheader("🚨 Safety Alerts")
            for alert in safety_alerts:
                if "CRITICAL" in alert or "DANGER" in alert:
                    st.error(f"🚨 {alert}")
                elif "risk" in alert.lower():
                    st.warning(f"⚠️ {alert}")
                else:
                    st.info(f"ℹ️ {alert}")
        
        # Create tabs for different result sections
        tab1, tab2, tab3, tab4 = st.tabs([
            "🔄 Drug Interactions", 
            "💊 Dosage Recommendations", 
            "🔄 Alternative Medications",
            "📊 Analysis Summary"
        ])
        
        with tab1:
            self.render_drug_interactions(result.get('interactions', []))
        
        with tab2:
            self.render_dosage_recommendations(result.get('dosage_recommendations', []))
        
        with tab3:
            self.render_alternatives(result.get('alternative_suggestions', []))
        
        with tab4:
            self.render_analysis_summary(result)
    
    def render_drug_interactions(self, interactions: List[Dict]):
        """Render drug interaction results"""
        if not interactions:
            st.success("✅ No drug interactions detected!")
            return
        
        st.subheader(f"Found {len(interactions)} Drug Interaction(s)")
        
        # Group interactions by severity
        severity_groups = {}
        for interaction in interactions:
            severity = interaction.get('severity', 'unknown')
            if severity not in severity_groups:
                severity_groups[severity] = []
            severity_groups[severity].append(interaction)
        
        # Display interactions by severity (most severe first)
        severity_order = ['contraindicated', 'major', 'moderate', 'minor']
        
        for severity in severity_order:
            if severity not in severity_groups:
                continue
            
            interactions_list = severity_groups[severity]
            severity_icon = {
                'contraindicated': '🚫',
                'major': '🔴',
                'moderate': '🟡',
                'minor': '🟢'
            }.get(severity, '⚪')
            
            st.markdown(f"### {severity_icon} {severity.title()} Interactions ({len(interactions_list)})")
            
            for interaction in interactions_list:
                css_class = 'interaction-major' if severity in ['contraindicated', 'major'] else 'interaction-moderate'
                
                st.markdown(f"""
                <div class="{css_class}">
                    <h4>⚠️ {interaction['drug1']} + {interaction['drug2']}</h4>
                    <p><strong>Description:</strong> {interaction['description']}</p>
                    <p><strong>Clinical Significance:</strong> {interaction['clinical_significance']}</p>
                    <p><strong>Recommendation:</strong> {interaction['recommendation']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    def render_dosage_recommendations(self, recommendations: List[Dict]):
        """Render dosage recommendations"""
        if not recommendations:
            st.info("ℹ️ No specific dosage recommendations available.")
            return
        
        st.subheader("💊 Age-Appropriate Dosage Recommendations")
        
        for rec in recommendations:
            with st.expander(f"💊 {rec['drug_name']}", expanded=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Recommended Dose:** {rec['recommended_dose']}")
                    st.write(f"**Frequency:** {rec['frequency']}")
                    if rec.get('duration'):
                        st.write(f"**Duration:** {rec['duration']}")
                
                with col2:
                    warnings = rec.get('warnings', [])
                    if warnings:
                        st.write("**⚠️ Warnings:**")
                        for warning in warnings:
                            st.error(f"• {warning}")
                    
                    instructions = rec.get('special_instructions', [])
                    if instructions:
                        st.write("**📋 Special Instructions:**")
                        for instruction in instructions:
                            st.info(f"• {instruction}")
    
    def render_alternatives(self, alternatives: List[Dict]):
        """Render alternative medication suggestions"""
        if not alternatives:
            st.info("ℹ️ No alternative medications suggested.")
            return
        
        st.subheader("🔄 Alternative Medication Suggestions")
        
        for alt in alternatives:
            with st.expander(f"🔄 {alt['name']}", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Generic Name:** {alt['generic_name']}")
                    st.write(f"**Reason for Alternative:** {alt['reason']}")
                
                with col2:
                    st.write(f"**Safety Profile:** {alt['safety_profile']}")
                    st.write(f"**Dosage Information:** {alt['dosage_info']}")
    
    def render_analysis_summary(self, result: Dict):
        """Render analysis summary with charts"""
        st.subheader("📊 Analysis Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            interactions = result.get('interactions', [])
            st.metric("Drug Interactions", len(interactions))
        
        with col2:
            dosage_recs = result.get('dosage_recommendations', [])
            st.metric("Dosage Recommendations", len(dosage_recs))
        
        with col3:
            alternatives = result.get('alternative_suggestions', [])
            st.metric("Alternative Suggestions", len(alternatives))
        
        with col4:
            safety_alerts = result.get('safety_alerts', [])
            st.metric("Safety Alerts", len(safety_alerts))
        
        # Interaction severity chart
        if interactions:
            severity_counts = {}
            for interaction in interactions:
                severity = interaction.get('severity', 'unknown')
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            if severity_counts:
                fig = px.pie(
                    values=list(severity_counts.values()),
                    names=list(severity_counts.keys()),
                    title="Drug Interactions by Severity",
                    color_discrete_map={
                        'contraindicated': '#d32f2f',
                        'major': '#f57c00',
                        'moderate': '#fbc02d',
                        'minor': '#388e3c'
                    }
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Extracted drugs information
        extracted_drugs = result.get('extracted_drugs', [])
        if extracted_drugs:
            st.subheader("📋 Extracted Drug Information")
            
            df_data = []
            for drug in extracted_drugs:
                df_data.append({
                    'Drug Name': drug.get('name', ''),
                    'Dosage': drug.get('dosage', 'Not specified'),
                    'Frequency': drug.get('frequency', 'Not specified'),
                    'Route': drug.get('route', 'Not specified'),
                    'Confidence': f"{drug.get('confidence', 0):.1%}"
                })
            
            if df_data:
                df = pd.DataFrame(df_data)
                st.dataframe(df, use_container_width=True)
    
    def render_tools_section(self):
        """Render additional tools and utilities"""
        st.header("🛠️ Additional Tools")
        
        tool_tab1, tool_tab2, tool_tab3 = st.tabs([
            "🔍 Drug Lookup", 
            "⚡ Quick Interaction Check", 
            "📊 Database Statistics"
        ])
        
        with tool_tab1:
            st.subheader("Drug Information Lookup")
            drug_name = st.text_input("Enter drug name:", placeholder="e.g., Aspirin")
            
            if drug_name and st.button("🔍 Get Drug Information"):
                with st.spinner("Fetching drug information..."):
                    result = self.call_api(f"/get-drug-info/{drug_name}")
                    
                    if result and 'drug_info' in result:
                        drug_info = result['drug_info']
                        
                        st.success(f"✅ Information for {drug_info['name']}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Generic Name:** {drug_info.get('generic_name', 'N/A')}")
                            st.write(f"**Category:** {drug_info.get('category', 'N/A')}")
                            st.write(f"**Description:** {drug_info.get('description', 'N/A')}")
                        
                        with col2:
                            side_effects = drug_info.get('side_effects', [])
                            if side_effects:
                                st.write("**Side Effects:**")
                                for effect in side_effects:
                                    st.write(f"• {effect}")
                            
                            contraindications = drug_info.get('contraindications', [])
                            if contraindications:
                                st.write("**Contraindications:**")
                                for contra in contraindications:
                                    st.write(f"• {contra}")
        
        with tool_tab2:
            st.subheader("Quick Interaction Check")
            drugs_input = st.text_input(
                "Enter drug names (comma-separated):", 
                placeholder="e.g., Aspirin, Warfarin, Lisinopril"
            )
            
            if drugs_input and st.button("⚡ Check Interactions"):
                with st.spinner("Checking for interactions..."):
                    result = self.call_api("/check-interactions", "GET", {"drug_names": drugs_input})
                    
                    if result:
                        interactions = result.get('interactions', [])
                        if interactions:
                            st.warning(f"⚠️ Found {len(interactions)} interaction(s)")
                            for interaction in interactions:
                                severity_icon = {
                                    'contraindicated': '🚫',
                                    'major': '🔴',
                                    'moderate': '🟡',
                                    'minor': '🟢'
                                }.get(interaction.get('severity', ''), '⚪')
                                
                                st.markdown(f"""
                                **{severity_icon} {interaction['drug1']} + {interaction['drug2']}**
                                - Severity: {interaction['severity'].title()}
                                - Description: {interaction['description']}
                                """)
                        else:
                            st.success("✅ No interactions found between these drugs!")
        
        with tool_tab3:
            st.subheader("Database Statistics")
            if st.button("📊 Get Database Stats"):
                with st.spinner("Fetching database statistics..."):
                    result = self.call_api("/database-stats")
                    
                    if result and 'database_statistics' in result:
                        stats = result['database_statistics']
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Total Drugs", stats.get('total_drugs', 0))
                        with col2:
                            st.metric("Total Interactions", stats.get('total_interactions', 0))
                        with col3:
                            st.metric("Drug Categories", len(stats.get('drug_categories', {})))
                        
                        # Category distribution chart
                        categories = stats.get('drug_categories', {})
                        if categories:
                            fig = px.bar(
                                x=list(categories.keys()),
                                y=list(categories.values()),
                                title="Drugs by Category",
                                labels={'x': 'Category', 'y': 'Number of Drugs'}
                            )
                            st.plotly_chart(fig, use_container_width=True)
    
    def run(self):
        """Main application runner"""
        self.render_header()
        
        # Check backend connectivity
        health_check = self.call_api("/health")
        if not health_check:
            st.error("❌ Backend server is not accessible. Please start the FastAPI server first.")
            st.code("cd backend && python app_server.py")
            return
        
        if health_check.get('status') == 'healthy':
            st.success("✅ Backend server connected successfully!")
        
        # Get patient information from sidebar
        patient_data = self.render_sidebar()
        
        # Main prescription verification section
        medications, raw_text = self.render_prescription_input()
        
        if medications or raw_text:
            if st.button("🔍 Verify Prescription", type="primary"):
                with st.spinner("Analyzing prescription..."):
                    # Prepare API request
                    prescription_data = {
                        "patient": patient_data,
                        "medications": medications,
                        "raw_prescription_text": raw_text
                    }
                    
                    # Call verification API
                    result = self.call_api("/verify-prescription", "POST", prescription_data)
                    
                    if result:
                        # Store result in session state for persistence
                        st.session_state['verification_result'] = result
                        st.success("✅ Prescription verification completed!")
        
        # Display results if available
        if 'verification_result' in st.session_state:
            self.render_verification_results(st.session_state['verification_result'])
        
        # Additional tools section
        st.markdown("---")
        self.render_tools_section()
        
        # Footer
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; color: #666;">
            <p>💊 Prescription Verification System v1.0 | 
            Built with Streamlit & FastAPI | 
            🔒 For educational and demonstration purposes</p>
        </div>
        """, unsafe_allow_html=True)

# Initialize and run the application
if __name__ == "__main__":
    app = PrescriptionVerificationApp()
    app.run()