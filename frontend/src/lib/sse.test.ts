import { afterEach, describe, expect, it, vi } from 'vitest';

vi.mock('./api', () => ({
  getBase: () => 'http://ultron.test',
  authHeaders: () => ({}),
}));
vi.mock('./timezone', () => ({
  timeZoneHeaders: () => ({}),
}));

import { streamChat, streamResearch } from './sse';

afterEach(() => {
  vi.unstubAllGlobals();
});

function responseFromChunks(chunks: string[]): Response {
  return new Response(
    new ReadableStream<Uint8Array>({
      start(controller) {
        const encoder = new TextEncoder();
        for (const chunk of chunks) controller.enqueue(encoder.encode(chunk));
        controller.close();
      },
    }),
  );
}

describe('SSE streaming', () => {
  it('keeps event names across network chunks and parses a final unterminated data line', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        responseFromChunks([
          'event: tool_call_start\n',
          'data: {"tool":"search"}',
        ]),
      ),
    );

    const events = [];
    for await (const event of streamChat({
      model: 'test',
      messages: [],
      stream: true,
    })) {
      events.push(event);
    }

    expect(events).toEqual([
      { event: 'tool_call_start', data: '{"tool":"search"}' },
    ]);
  });

  it('parses a final unterminated research event', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        responseFromChunks(['data: {"type":"synthesis","text":"done"}']),
      ),
    );

    const events = [];
    for await (const event of streamResearch('query')) events.push(event);

    expect(events).toEqual([{ type: 'synthesis', text: 'done' }]);
  });

  it('reports an OK response without a stream body clearly', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(null, { status: 204 })));

    await expect(async () => {
      for await (const _ of streamResearch('query')) {
        // Consume the generator to trigger the request.
      }
    }).rejects.toThrow('Research response did not include a stream body');
  });
});
