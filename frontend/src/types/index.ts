/** TypeScript types matching all API response shapes. */

export interface User {
  id: string;
  username: string;
  display_name: string;
  is_admin: boolean;
  created_at: string;
}

export interface CardSummary {
  id: string;
  title: string;
  body: string;
  owner_id: string;
  owner_display_name: string;
  created_at: string;
  updated_at: string;
  link_count: number;
}

export interface LinkedCard {
  link_id: string;
  direction: "inbound" | "outbound";
  linked_card_id: string;
  linked_card_title: string;
  linked_card_owner_display_name: string;
  creator_id: string;
  created_at: string;
}

export interface CommentItem {
  id: string;
  author_id: string;
  author_display_name: string;
  body: string;
  created_at: string;
}

export interface CardDetail extends CardSummary {
  links: LinkedCard[];
  comments: CommentItem[];
}

export interface Link {
  id: string;
  card_a_id: string;
  card_b_id: string;
  creator_id: string;
  creator_display_name: string;
  created_at: string;
}

export interface GraphNode {
  id: string;
  title: string;
  owner_id: string;
  owner_display_name: string;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface ApiResponse<T> {
  data: T;
}

export interface ApiError {
  error: {
    code: string;
    message: string;
  };
}
