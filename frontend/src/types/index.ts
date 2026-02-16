/**
 * TypeScript type definitions for the application
 */

export type SeverityLevel = 'critical' | 'high' | 'medium' | 'low';

export interface PlanNode {
  node_type: string;
  relation_name?: string;
  alias?: string;
  startup_cost: number;
  total_cost: number;
  plan_rows: number;
  plan_width: number;
  actual_time_first?: number;
  actual_time_last?: number;
  actual_rows?: number;
  actual_loops?: number;
  filter?: string;
  rows_removed_by_filter?: number;
  join_type?: string;
  index_name?: string;
  index_cond?: string;
  children: PlanNode[];
}

export interface ExecutionPlan {
  root: PlanNode;
  total_cost: number;
  total_time?: number;
  total_rows?: number;
  planning_time?: number;
  execution_time?: number;
  triggers: any[];
}

export interface AntiPattern {
  pattern_type: string;
  severity: SeverityLevel;
  description: string;
  recommendation: string;
  impact: string;
  location?: string;
}

export interface IndexRecommendation {
  table: string;
  columns: string[];
  index_type: string;
  reason: string;
  ddl: string;
  estimated_benefit: string;
  priority: SeverityLevel;
}

export interface QueryRewrite {
  original: string;
  rewritten: string;
  reason: string;
  benefit: string;
}

export interface OptimizationResult {
  anti_patterns: AntiPattern[];
  index_recommendations: IndexRecommendation[];
  query_rewrites: QueryRewrite[];
  general_recommendations: string[];
}

export interface AIExplanation {
  overview: string;
  execution_flow: string;
  key_operations: string[];
  performance_insights: string[];
  detailed_explanation?: string;
}

export interface QueryAnalysisResponse {
  query: string;
  is_valid: boolean;
  validation_message?: string;
  complexity: string;
  tables: string[];
  execution_plan?: ExecutionPlan;
  ai_explanation?: AIExplanation;
  optimization?: OptimizationResult;
  analyzed_at: string;
}

export interface ComparisonMetrics {
  cost_before: number;
  cost_after: number;
  cost_improvement: number;
  time_before?: number;
  time_after?: number;
  time_improvement?: number;
  operations_before: number;
  operations_after: number;
}

export interface ComparisonResponse {
  original_plan: ExecutionPlan;
  optimized_plan: ExecutionPlan;
  metrics: ComparisonMetrics;
  improvements: string[];
  comparison_text: string;
}

export interface LearningConcept {
  concept: string;
  simple_explanation: string;
  detailed_explanation?: string;
  example?: string;
  related_concepts: string[];
}

export interface DatabaseConfig {
  host: string;
  port: number;
  database: string;
  user: string;
  password: string;
}
