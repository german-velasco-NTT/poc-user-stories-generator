export type TaskStatus = 'pending' | 'processing' | 'completed' | 'failed';

export interface TaskCreateResponse {
  task_id: string;
}

export interface TaskResponse {
  task_id: string;
  status: TaskStatus;
  filename: string;
  created_at: string;
  updated_at: string;
  error?: string | null;
  result_markdown?: string | null;
}
