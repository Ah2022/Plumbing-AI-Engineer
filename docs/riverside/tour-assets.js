// Read the published tour archive so both HTML guides can share its media and records.
async function openTour() {
  const archive = document.querySelector('#tour-archive').href;
  const status = document.querySelector('#tour-status');
  const response = await fetch(archive);
  if (!response.ok) throw new Error('Archive request failed');
  const bytes = new Uint8Array(await response.arrayBuffer());
  const view = new DataView(bytes.buffer);
  // The checked-in, single-volume ZIP uses no archive comment or ZIP64 entries.
  const end = bytes.length - 22;
  if (view.getUint32(end, true) !== 0x06054b50) throw new Error('Invalid tour archive');
  const entries = new Map();
  const decoder = new TextDecoder();
  let offset = view.getUint32(end + 16, true);
  for (let i = 0; i < view.getUint16(end + 10, true); i++) {
    if (view.getUint32(offset, true) !== 0x02014b50) throw new Error('Invalid tour index');
    const length = view.getUint16(offset + 28, true);
    const name = decoder.decode(bytes.subarray(offset + 46, offset + 46 + length));
    entries.set(name, {local: view.getUint32(offset + 42, true),
      size: view.getUint32(offset + 20, true), method: view.getUint16(offset + 10, true)});
    offset += 46 + length + view.getUint16(offset + 30, true) + view.getUint16(offset + 32, true);
  }
  const types = {mp4:'video/mp4', webp:'image/webp', png:'image/png', jpg:'image/jpeg',
    json:'application/json', pdf:'application/pdf', csv:'text/csv;charset=utf-8'};
  const urls = new Map();
  async function unpack(name) {
    if (!entries.has(name) && entries.has(name + '.webp')) name += '.webp';
    if (urls.has(name)) return urls.get(name);
    const entry = entries.get(name);
    if (!entry) throw new Error('Missing tour asset: ' + name);
    const start = entry.local + 30 + view.getUint16(entry.local + 26, true) + view.getUint16(entry.local + 28, true);
    let file = new Blob([bytes.subarray(start, start + entry.size)]);
    if (entry.method === 8) file = await new Response(file.stream().pipeThrough(new DecompressionStream('deflate-raw'))).blob();
    else if (entry.method !== 0) throw new Error('Unknown tour compression');
    const url = URL.createObjectURL(file.slice(0, file.size, types[name.split('.').pop()] || 'application/octet-stream'));
    urls.set(name, url);
    return url;
  }
  for (const node of document.querySelectorAll('[data-tour-file]')) {
    const attr = node.tagName === 'A' ? 'href' : 'src';
    node.setAttribute(attr, await unpack(node.dataset.tourFile));
  }
  status.hidden = true;
}
openTour().catch(() => {
  document.querySelector('#tour-message').textContent = 'The supporting files could not load in this browser. ';
});
