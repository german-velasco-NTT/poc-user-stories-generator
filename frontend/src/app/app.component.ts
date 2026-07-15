import { Component } from '@angular/core';
import { GeneratorComponent } from './pages/generator/generator.component';

@Component({
  selector: 'app-root',
  imports: [GeneratorComponent],
  template: '<app-generator />',
  styles: [],
})
export class AppComponent {}
