"""
Main Streamlit Application - AI Database Query Optimizer
"""

import streamlit as st
import yaml
import os
from pathlib import Path

# Import services
from src.data_access.db_connector import DatabaseConnector
from src.services.query_parser import QueryParserService
from src.services.plan_extractor import PlanExtractorService
from src.services.anti_pattern_detector import AntiPatternDetector
from src.services.optimizer import OptimizerService
from src.services.ai_explainer import AIExplainerService
from src.services.visualization import VisualizationService
from src.services.comparison import ComparisonService
from src.services.learning import LearningService
from src.utils.logger import get_logger
from src.utils.formatters import Formatter

# Configure page
st.set_page_config(
    page_title="AI Database Query Optimizer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize logger
logger = get_logger(__name__)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


def load_config():
    """Load application configuration"""
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return {}


def initialize_session_state():
    """Initialize Streamlit session state"""
    if 'db_connector' not in st.session_state:
        st.session_state.db_connector = None
    
    if 'current_plan' not in st.session_state:
        st.session_state.current_plan = None
    
    if 'optimized_plan' not in st.session_state:
        st.session_state.optimized_plan = None
    
    if 'optimization_result' not in st.session_state:
        st.session_state.optimization_result = None
    
    if 'beginner_mode' not in st.session_state:
        st.session_state.beginner_mode = True
    
    if 'history' not in st.session_state:
        st.session_state.history = []


def sidebar_config():
    """Render sidebar configuration"""
    with st.sidebar:
        st.title("⚙️ Configuration")
        
        # Database connection
        st.header("Database Connection")
        
        host = st.text_input("Host", value="localhost")
        port = st.number_input("Port", value=5432, min_value=1, max_value=65535)
        database = st.text_input("Database", value="testdb")
        user = st.text_input("User", value="postgres")
        password = st.text_input("Password", type="password")
        
        if st.button("Connect to Database"):
            try:
                db_connector = DatabaseConnector()
                db_connector.update_config(host, port, database, user, password)
                
                success, error = db_connector.test_connection()
                
                if success:
                    st.session_state.db_connector = db_connector
                    st.success("✅ Connected successfully!")
                    logger.info(f"Connected to database: {host}:{port}/{database}")
                else:
                    st.error(f"❌ Connection failed: {error}")
                    logger.error(f"Database connection failed: {error}")
            
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                logger.error(f"Database connection error: {e}")
        
        # Display connection status
        if st.session_state.db_connector:
            st.success("🟢 Database Connected")
        else:
            st.warning("🔴 Not Connected")
        
        st.divider()
        
        # Learning mode toggle
        st.header("Learning Mode")
        st.session_state.beginner_mode = st.toggle(
            "Enable Beginner Mode",
            value=st.session_state.beginner_mode,
            help="Use simpler explanations and more educational content"
        )
        
        st.divider()
        
        # AI Settings
        st.header("AI Explainer")
        use_ai = st.checkbox("Enable AI Explanations", value=False)
        
        if use_ai:
            api_key = st.text_input("OpenAI API Key", type="password", 
                                   help="Enter your OpenAI API key for AI-powered explanations")
            if api_key:
                os.environ['OPENAI_API_KEY'] = api_key
        
        st.divider()
        
        # About
        st.header("About")
        st.info("""
        **AI Database Query Optimizer**
        
        Version 1.0.0
        
        A production-quality tool for analyzing, optimizing, and understanding PostgreSQL query execution plans.
        
        Features:
        - Query analysis
        - Execution plan visualization
        - Anti-pattern detection
        - Optimization suggestions
        - Learning mode
        """)


def main_interface():
    """Render main interface"""
    
    # Header
    st.markdown('<div class="main-header">🔍 AI Database Query Optimizer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Analyze, Optimize, and Understand Your Database Queries</div>', unsafe_allow_html=True)
    
    # Check database connection
    if not st.session_state.db_connector:
        st.warning("⚠️ Please connect to a database using the sidebar configuration.")
        return
    
    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 Query Analysis",
        "📊 Visualization",
        "🔄 Comparison",
        "📚 Learning Center",
        "📜 History"
    ])
    
    with tab1:
        query_analysis_tab()
    
    with tab2:
        visualization_tab()
    
    with tab3:
        comparison_tab()
    
    with tab4:
        learning_center_tab()
    
    with tab5:
        history_tab()


def query_analysis_tab():
    """Query analysis tab"""
    st.header("Query Analysis")
    
    # Sample queries
    with st.expander("📋 Sample Queries"):
        st.code("""
-- Simple SELECT
SELECT * FROM users WHERE email = 'user@example.com';

-- JOIN Query
SELECT u.name, o.total 
FROM users u 
JOIN orders o ON u.id = o.user_id 
WHERE o.status = 'completed';

-- Subquery
SELECT u.name, 
       (SELECT COUNT(*) FROM orders WHERE user_id = u.id) as order_count
FROM users u
WHERE u.created_at > '2024-01-01';
        """, language="sql")
    
    # Query input
    query = st.text_area(
        "Enter your SQL query:",
        height=200,
        placeholder="SELECT * FROM table WHERE condition..."
    )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        analyze_button = st.button("🔍 Analyze Query", type="primary", use_container_width=True)
    
    with col2:
        analyze_with_execution = st.button("⚡ Analyze with Execution", use_container_width=True)
    
    with col3:
        clear_button = st.button("🗑️ Clear", use_container_width=True)
    
    if clear_button:
        st.session_state.current_plan = None
        st.session_state.optimization_result = None
        st.rerun()
    
    if analyze_button or analyze_with_execution:
        if not query.strip():
            st.error("Please enter a query.")
            return
        
        run_analysis(query, execute=analyze_with_execution)


def run_analysis(query: str, execute: bool = False):
    """Run query analysis"""
    with st.spinner("Analyzing query..."):
        try:
            # Initialize services
            parser = QueryParserService()
            extractor = PlanExtractorService(st.session_state.db_connector)
            detector = AntiPatternDetector(st.session_state.db_connector)
            optimizer = OptimizerService(st.session_state.db_connector)
            explainer = AIExplainerService(use_llm=False)
            
            # Parse query
            query_model = parser.parse(query)
            
            if not query_model.is_valid:
                st.error("❌ Query validation failed:")
                for error in query_model.validation_errors:
                    st.error(f"- {error}")
                return
            
            # Show warnings
            if query_model.warnings:
                for warning in query_model.warnings:
                    st.warning(f"⚠️ {warning}")
            
            # Extract execution plan
            execution_plan = extractor.extract_plan(query, analyze=execute)
            st.session_state.current_plan = execution_plan
            
            # Detect anti-patterns
            anti_patterns = detector.detect(query_model, execution_plan)
            
            # Generate optimizations
            optimization_result = optimizer.optimize(query_model, execution_plan, anti_patterns)
            st.session_state.optimization_result = optimization_result
            
            # Generate explanation
            explanation = explainer.explain_plan(execution_plan, st.session_state.beginner_mode)
            
            # Add to history
            st.session_state.history.append({
                'query': query,
                'plan': execution_plan,
                'optimization': optimization_result
            })
            
            # Display results
            display_analysis_results(
                query_model,
                execution_plan,
                anti_patterns,
                optimization_result,
                explanation
            )
            
            st.success("✅ Analysis complete!")
            
        except Exception as e:
            st.error(f"❌ Analysis failed: {str(e)}")
            logger.error(f"Analysis failed: {e}", exc_info=True)


def display_analysis_results(query_model, execution_plan, anti_patterns, optimization_result, explanation):
    """Display analysis results"""
    
    # Metrics
    st.subheader("📊 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Cost", Formatter.format_cost(execution_plan.total_cost))
    
    with col2:
        if execution_plan.execution_time:
            st.metric("Execution Time", Formatter.format_time(execution_plan.execution_time))
        else:
            st.metric("Execution Time", "Not measured")
    
    with col3:
        st.metric("Operations", len(execution_plan.get_all_nodes()))
    
    with col4:
        st.metric("Anti-Patterns", len(anti_patterns))
    
    # Explanation
    st.subheader("💡 AI Explanation")
    st.markdown(explanation)
    
    # Anti-patterns
    if anti_patterns:
        st.subheader("⚠️ Detected Anti-Patterns")
        for ap in anti_patterns:
            with st.expander(f"🔴 {ap.title} ({ap.severity.value.upper()})"):
                st.markdown(f"**Description:** {ap.description}")
                st.markdown(f"**Impact:** {ap.performance_impact}")
                if ap.estimated_impact:
                    st.markdown(f"**Estimated Impact:** {ap.estimated_impact}")
                st.markdown(f"**Recommendation:** {ap.recommendation}")
                if ap.fix_example:
                    st.code(ap.fix_example, language="sql")
    
    # Optimization recommendations
    if optimization_result.index_recommendations:
        st.subheader("🔧 Index Recommendations")
        for idx_rec in optimization_result.index_recommendations:
            with st.expander(f"📚 Index on {idx_rec.table_name}.{', '.join(idx_rec.columns)}"):
                st.markdown(f"**Priority:** {idx_rec.priority.value.upper()}")
                st.markdown(f"**Reason:** {idx_rec.reason}")
                st.markdown(f"**Expected Benefit:** {idx_rec.expected_benefit}")
                if idx_rec.estimated_performance_gain:
                    st.markdown(f"**Performance Gain:** {idx_rec.estimated_performance_gain}")
                st.code(idx_rec.create_index_ddl, language="sql")
    
    # Query rewrites
    if optimization_result.query_rewrites:
        st.subheader("✍️ Query Rewrite Suggestions")
        for rewrite in optimization_result.query_rewrites:
            with st.expander(f"📝 {rewrite.optimization_type}"):
                st.markdown(f"**Reason:** {rewrite.reason}")
                st.markdown(f"**Expected Improvement:** {rewrite.expected_improvement}")
                st.code(rewrite.rewritten_query, language="sql")


def visualization_tab():
    """Visualization tab"""
    st.header("Execution Plan Visualization")
    
    if not st.session_state.current_plan:
        st.info("👈 Analyze a query first to see visualizations.")
        return
    
    viz_service = VisualizationService()
    
    # Metrics dashboard
    st.subheader("📈 Metrics Dashboard")
    metrics_fig = viz_service.visualize_metrics(st.session_state.current_plan)
    st.plotly_chart(metrics_fig, use_container_width=True)
    
    # Execution plan tree
    st.subheader("🌳 Execution Plan Tree")
    tree_fig = viz_service.visualize_plan(st.session_state.current_plan)
    st.plotly_chart(tree_fig, use_container_width=True)
    
    # Cost breakdown
    st.subheader("💰 Cost Breakdown")
    cost_fig = viz_service.visualize_cost_breakdown(st.session_state.current_plan)
    st.plotly_chart(cost_fig, use_container_width=True)


def comparison_tab():
    """Comparison tab"""
    st.header("Plan Comparison")
    
    if not st.session_state.current_plan:
        st.info("👈 Analyze a query first.")
        return
    
    st.markdown("""
    Compare execution plans before and after optimization.
    
    To use this feature:
    1. Analyze your original query
    2. Apply suggested optimizations (create indexes, rewrite query)
    3. Analyze the optimized query
    4. View the comparison here
    """)
    
    if st.session_state.optimized_plan:
        comparison_service = ComparisonService()
        comparison = comparison_service.compare(
            st.session_state.current_plan,
            st.session_state.optimized_plan
        )
        
        # Display comparison
        st.subheader("📊 Comparison Summary")
        comparison_text = comparison_service.generate_comparison_text(
            comparison,
            st.session_state.beginner_mode
        )
        st.markdown(comparison_text)
        
        # Side-by-side metrics
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Original Cost", 
                     Formatter.format_cost(comparison['summary']['original_cost']))
        
        with col2:
            st.metric("Optimized Cost",
                     Formatter.format_cost(comparison['summary']['optimized_cost']),
                     delta=f"{comparison['summary']['cost_improvement_percentage']:.1f}%")
    else:
        st.info("Analyze an optimized version of your query to see the comparison.")


def learning_center_tab():
    """Learning center tab"""
    st.header("📚 Learning Center")
    
    learning_service = LearningService()
    
    # Glossary search
    st.subheader("🔍 Concept Glossary")
    search_term = st.text_input("Search for a concept:", placeholder="e.g., Sequential Scan")
    
    if search_term:
        results = learning_service.search_glossary(search_term)
        if results:
            for result in results:
                with st.expander(f"📖 {result['term']}"):
                    entry = result['entry']
                    st.markdown(f"**Simple Explanation:**\n{entry['simple']}")
                    st.markdown(f"\n**Detailed Explanation:**\n{entry['detailed']}")
                    st.markdown(f"\n**When Used:**\n{entry['when_used']}")
                    st.markdown(f"\n**Performance:**\n{entry['performance']}")
        else:
            st.info("No matching concepts found.")
    
    # All concepts
    with st.expander("📚 Browse All Concepts"):
        concepts = learning_service.get_all_concepts()
        for concept in concepts:
            st.markdown(f"**{concept}:** {learning_service.explain_concept(concept)}")
    
    # Tips for current query
    if st.session_state.current_plan:
        st.subheader("💡 Tips for Your Query")
        tips = learning_service.generate_learning_tips(st.session_state.current_plan)
        for tip in tips:
            st.markdown(tip)
    
    # Step-by-step execution
    if st.session_state.current_plan:
        st.subheader("🔄 Step-by-Step Execution")
        steps = learning_service.generate_step_by_step(st.session_state.current_plan)
        for step in steps:
            with st.expander(f"Step {step['number']}: {step['operation']}"):
                st.markdown(step['description'])
                st.info(f"**What this means:** {step['simple_explanation']}")
                st.metric("Cost", Formatter.format_cost(step['details']['cost']))
                st.metric("Estimated Rows", Formatter.format_rows(step['details']['rows']))


def history_tab():
    """History tab"""
    st.header("📜 Query History")
    
    if not st.session_state.history:
        st.info("No queries analyzed yet.")
        return
    
    for i, entry in enumerate(reversed(st.session_state.history), 1):
        with st.expander(f"Query #{len(st.session_state.history) - i + 1}"):
            st.code(entry['query'], language="sql")
            st.metric("Cost", Formatter.format_cost(entry['plan'].total_cost))
            if entry['plan'].execution_time:
                st.metric("Time", Formatter.format_time(entry['plan'].execution_time))
            st.metric("Anti-Patterns", len(entry['optimization'].anti_patterns))


def main():
    """Main application"""
    initialize_session_state()
    sidebar_config()
    main_interface()


if __name__ == "__main__":
    main()
