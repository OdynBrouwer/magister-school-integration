import { strict as assert } from 'node:assert';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { runInNewContext } from 'node:vm';

function setup() {
  const observers = [];
  class Clock extends Date {
    constructor(...args) {
      super(...(args.length ? args : ['2026-12-17T15:40:00']));
    }
  }
  const context = {
    LitElement: class {
      connectedCallback() {}
      disconnectedCallback() {}
    },
    html: (strings, ...values) => ({ strings, values }),
    css: () => '',
    ref: callback => ({ callback }),
    customElements: {
      get: () => undefined,
      define: (_name, component) => { context.Card = component; },
    },
    IntersectionObserver: class {
      constructor(callback) {
        this.callback = callback;
        this.observed = new Set();
        observers.push(this);
      }
      observe(element) { this.observed.add(element); }
      unobserve(element) { this.observed.delete(element); }
      disconnect() { this.observed.clear(); }
      show(element) {
        if (this.observed.has(element)) {
          this.callback([{ target: element, isIntersecting: true }]);
        }
      }
    },
    Date: Clock,
  };
  const source = readFileSync(new URL('./src/magister-school-card.js', import.meta.url), 'utf8')
    .replace("import { LitElement, html, css } from 'lit';", '')
    .replace("import { ref } from 'lit/directives/ref.js';", '');
  runInNewContext(source, context);

  const target = {
    dataset: { start: '2026-12-17 15:10:00' },
    classList: { contains: value => value === 'les-nu' },
    getBoundingClientRect: () => ({ top: 900 - content.scrollTop }),
  };
  const content = {
    clientHeight: 400,
    scrollHeight: 1044,
    scrollTop: 0,
    isConnected: true,
    querySelectorAll: () => [target],
    getBoundingClientRect: () => ({ top: 0 }),
    scrollTo: ({ top }) => {
      content.scrollTop = Math.max(0, Math.min(top, content.scrollHeight - content.clientHeight));
    },
  };
  const card = new context.Card();
  card.setConfig({});
  card.isConnected = true;
  return { card, content, target, observers };
}

test('scrolls only after the populated widget becomes visible', () => {
  const { card, content, observers } = setup();
  card.connectedCallback();
  card._data = { afspraken: [] };
  const empty = card._renderRoosterInhoud([], 'meta', 'Leeg');
  assert.equal(empty.values.some(value => value?.callback), false);
  card._data.afspraken = [{ soort: 'Les', start: '2026-12-17 15:10:00' }];
  const populated = card._renderRoosterInhoud(card._data.afspraken, 'meta', 'Leeg');
  const directive = populated.values.find(value => value?.callback);
  directive.callback(content);
  assert.equal(content.scrollTop, 0);
  observers[0].show(content);
  assert.equal(content.scrollTop, 644);
  content.scrollTop = 100;
  observers[0].show(content);
  assert.equal(content.scrollTop, 100);
});

test('reconnects the ref and observes again after navigation', () => {
  const { card, content, observers } = setup();
  card.connectedCallback();
  card._roosterRefs.meta(content);
  observers[0].show(content);
  card._roosterRefs.meta(undefined);
  card.disconnectedCallback();
  content.scrollTop = 0;
  card.connectedCallback();
  card._roosterRefs.meta(content);
  observers[1].show(content);
  assert.equal(content.scrollTop, 644);
  observers[0].callback([{ target: content, isIntersecting: true }]);
  assert.equal(observers[0].observed.size, 0);
});

test('always registers scrolling regardless of a legacy current_lesson setting', () => {
  const { card } = setup();
  card._data = { afspraken: [{ soort: 'Les', start: '2026-12-17 15:10:00' }] };
  card.setConfig({ current_lesson: 'none' });
  const template = card._renderRoosterInhoud(card._data.afspraken, 'meta', 'Leeg');
  assert.equal(template.values.some(value => value?.callback), true);
  assert.equal(card._huidigeLesModus, undefined);
  assert.equal(card._isHuidigeLes({
    start: '2026-12-17 15:10:00',
    einde: '2026-12-17 16:00:00',
  }), true);
});

test('registers only populated timetable widgets', () => {
  const { card } = setup();
  card._data = {
    afspraken: [
      { soort: 'Les', start: '2026-12-17 15:10:00' },
      { soort: 'Les', start: '2026-12-18 15:10:00' },
    ],
    wijzigingen: [{ start: '2026-12-17 15:10:00' }],
  };
  for (const render of ['_renderRoosterWidget', '_renderRoosterMetaWidget', '_renderRoosterMorgenWidget', '_renderWijzigingenWidget']) {
    const nested = card[render]().values.find(value => value?.values?.some(item => item?.callback));
    assert.ok(nested, `${render} should register its populated timetable`);
  }
});

test('chooses the next non-cancelled appointment today when no lesson is current', () => {
  const { card, content } = setup();
  const makeItem = (start, cancelled, top) => ({
    dataset: { start },
    classList: { contains: value => value === 'uitval' && cancelled },
    getBoundingClientRect: () => ({ top }),
  });
  content.querySelectorAll = () => [
    makeItem('2026-12-17 15:50:00', true, 200),
    makeItem('2026-12-18 15:50:00', false, 300),
    makeItem('2026-12-17 16:00:00', false, 500),
  ];
  card._scrollNaarHuidigeLes(content);
  assert.equal(content.scrollTop, 496);
});

test('does not scroll when no target exists', () => {
  const { card, content } = setup();
  card.setConfig({ current_lesson: 'none' });
  card._scrollNaarHuidigeLes(content);
  assert.equal(content.scrollTop, 644);
  content.scrollTop = 0;
  content.querySelectorAll = () => [];
  card._scrollNaarHuidigeLes(content);
  assert.equal(content.scrollTop, 0);
});
