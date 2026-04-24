import { Component, Input } from '@angular/core';

@Component({
  selector: 'app-tab-renderer',
  standalone: true,
  templateUrl: './tab-renderer.component.html',
  styleUrls: ['./tab-renderer.component.scss'],
})
export class TabRendererComponent {
  rendered = '';
  @Input() compact = false;

  @Input() set frets(value: (number | string)[]) {
    this.rendered = this.render(value, this._fingers);
  }

  private _fingers: (number | string)[] | null = null;

  @Input() set fingers(value: (number | string)[] | undefined | null) {
    this._fingers = value ?? null;
    this.rendered = this.render(this._lastFrets, this._fingers);
  }

  private _lastFrets: (number | string)[] = [];

  private render(
    tab: (number | string)[],
    fingers?: (number | string)[] | null,
  ): string {
    this._lastFrets = tab;
    const strings = ['e', 'B', 'G', 'D', 'A', 'E'];
    let max = 0, min = 99;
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

    const colWidth = this.compact ? 3 : 4;
    let out = ' '.repeat(colWidth);
    for (let f = start; f <= end; f++) {
      const label = String(f);
      out += label;
      out += ' '.repeat(colWidth - label.length);
    }
    out += '\n';

    for (let i = 0; i < 6; i++) {
      const fVal = tab[5 - i];
      const muted = fVal === 'x' || fVal === 'X';
      const nF = muted ? 0 : Number(fVal);
      out += strings[i] + (muted ? ' x|' : nF === 0 ? ' 0|' : '  |');

      for (let f = start; f <= end; f++) {
        if (!muted && f === nF) {
          const finger = fingers?.[5 - i];
          const fn =
            finger !== undefined && finger !== null && finger !== 0 && finger !== 'x'
              ? String(finger)
              : '•';
          out += this.compact ? `-${fn}|` : `-${fn}-|`;
        } else {
          out += this.compact ? '--|' : '---|';
        }
      }
      out += '\n';
    }
    return out;
  }
}
