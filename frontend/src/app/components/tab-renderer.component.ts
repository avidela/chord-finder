import { Component, Input } from '@angular/core';

@Component({
  selector: 'app-tab-renderer',
  standalone: true,
  template: `<pre class="tab-block">{{ rendered }}</pre>`,
  styles: [`
    .tab-block {
      font-family: 'SF Mono', 'Fira Code', monospace;
      font-size: 0.625rem;
      line-height: 1.1;
      color: var(--tab-text);
      background: var(--tab-bg);
      padding: 0.75rem;
      border-radius: var(--radius);
      overflow-x: auto;
      white-space: pre;
      margin: 0;
    }
  `],
})
export class TabRendererComponent {
  rendered = '';

  @Input() set frets(value: (number | string)[]) {
    this.rendered = this.render(value);
  }

  private render(tab: (number | string)[]): string {
    const strings = ['e', 'B', 'G', 'D', 'A', 'E'];
    let max = 0;
    let min = 99;
    let hasO = false;

    for (const f of tab) {
      if (f !== 'x' && f !== 'X') {
        const v = Number(f);
        if (v === 0) hasO = true;
        if (v > 0 && v < min) min = v;
        if (v > max) max = v;
      }
    }
    if (min === 99) min = 1;
    const start = (hasO && min > 3) ? min - 1 : (!hasO && min > 2 ? min : 1);
    const end = Math.max(start + 2, max);

    let out = '    ';
    for (let f = start; f <= end; f++) out += f < 10 ? `${f}  ` : `${f} `;
    out += '\n';

    for (let i = 0; i < 6; i++) {
      const fVal = tab[5 - i];
      const muted = fVal === 'x' || fVal === 'X';
      const nF = muted ? 0 : Number(fVal);
      out += strings[i] + (muted ? ' x|' : nF === 0 ? ' 0|' : '  |');
      for (let f = start; f <= end; f++) {
        if (!muted && f === nF) out += '-•-|';
        else out += '---|';
      }
      out += '\n';
    }
    return out;
  }
}
