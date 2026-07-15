import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { TaskCreateResponse, TaskResponse } from '../models/task.model';

@Injectable({ providedIn: 'root' })
export class TaskApiService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiBaseUrl;

  createTask(file: File): Observable<TaskCreateResponse> {
    const formData = new FormData();
    formData.append('file', file, file.name);
    return this.http.post<TaskCreateResponse>(`${this.baseUrl}/api/tasks`, formData);
  }

  getTask(taskId: string): Observable<TaskResponse> {
    return this.http.get<TaskResponse>(`${this.baseUrl}/api/tasks/${taskId}`);
  }

  downloadUrl(taskId: string): string {
    return `${this.baseUrl}/api/tasks/${taskId}/download`;
  }
}
