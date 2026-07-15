import { CommonModule } from '@angular/common';
import { Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { marked } from 'marked';
import { interval, switchMap, takeWhile, tap, catchError, of, finalize } from 'rxjs';

import { environment } from '../../../environments/environment';
import { TaskResponse } from '../../models/task.model';
import { TaskApiService } from '../../services/task-api.service';

@Component({
  selector: 'app-generator',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './generator.component.html',
  styleUrl: './generator.component.css',
})
export class GeneratorComponent {
  private readonly taskApi = inject(TaskApiService);
  private readonly sanitizer = inject(DomSanitizer);
  private readonly destroyRef = inject(DestroyRef);

  readonly selectedFile = signal<File | null>(null);
  readonly currentTask = signal<TaskResponse | null>(null);
  readonly renderedMarkdown = signal<SafeHtml | null>(null);
  readonly isSubmitting = signal(false);
  readonly isPolling = signal(false);
  readonly errorMessage = signal<string | null>(null);

  readonly acceptedExtensions = '.txt,.md,.docx,.pdf';
  readonly maxSizeMb = 10;

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0] ?? null;
    this.errorMessage.set(null);
    this.selectedFile.set(file);
  }

  submit(): void {
    const file = this.selectedFile();
    if (!file) {
      this.errorMessage.set('Seleccione un documento antes de iniciar la tarea.');
      return;
    }

    if (file.size > this.maxSizeMb * 1024 * 1024) {
      this.errorMessage.set(`El archivo supera el límite de ${this.maxSizeMb} MB.`);
      return;
    }

    this.isSubmitting.set(true);
    this.errorMessage.set(null);
    this.currentTask.set(null);
    this.renderedMarkdown.set(null);

    this.taskApi
      .createTask(file)
      .pipe(
        tap((response) => this.startPolling(response.task_id)),
        catchError((error) => {
          this.errorMessage.set(this.extractError(error));
          return of(null);
        }),
        finalize(() => this.isSubmitting.set(false)),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe();
  }

  downloadResult(): void {
    const task = this.currentTask();
    if (!task || task.status !== 'completed') {
      return;
    }
    window.open(this.taskApi.downloadUrl(task.task_id), '_blank');
  }

  reset(): void {
    this.selectedFile.set(null);
    this.currentTask.set(null);
    this.renderedMarkdown.set(null);
    this.errorMessage.set(null);
    this.isPolling.set(false);
  }

  statusLabel(status: TaskResponse['status'] | undefined): string {
    switch (status) {
      case 'pending':
        return 'Pendiente';
      case 'processing':
        return 'Procesando';
      case 'completed':
        return 'Completada';
      case 'failed':
        return 'Fallida';
      default:
        return 'Sin iniciar';
    }
  }

  private startPolling(taskId: string): void {
    this.isPolling.set(true);

    interval(environment.pollIntervalMs)
      .pipe(
        switchMap(() => this.taskApi.getTask(taskId)),
        tap((task) => this.handleTaskUpdate(task)),
        takeWhile((task) => task.status === 'pending' || task.status === 'processing', true),
        finalize(() => this.isPolling.set(false)),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe({
        error: (error) => this.errorMessage.set(this.extractError(error)),
      });
  }

  private handleTaskUpdate(task: TaskResponse): void {
    this.currentTask.set(task);

    if (task.status === 'completed' && task.result_markdown) {
      const html = marked.parse(task.result_markdown, { async: false }) as string;
      this.renderedMarkdown.set(this.sanitizer.bypassSecurityTrustHtml(html));
    }

    if (task.status === 'failed') {
      this.errorMessage.set(task.error ?? 'La tarea falló sin detalle.');
    }
  }

  private extractError(error: unknown): string {
    if (typeof error === 'object' && error !== null && 'error' in error) {
      const payload = (error as { error?: { detail?: string } }).error;
      if (payload?.detail) {
        return payload.detail;
      }
    }
    return 'Ocurrió un error inesperado. Intente nuevamente.';
  }
}
