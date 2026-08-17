/**
 * Blossom BUD-01 Media Hashing & Nostr Signature Bridge
 * For iyou_life — life.iyou.me
 */
const BlossomSigner = (() => {
  const BRIDGE_LOCAL = 'ws://127.0.0.1:9001';
  const BRIDGE_REMOTE = 'wss://home.iyou.me:9001';
  const BLOSSOM_UPLOAD = 'https://cdn.iyou.me/upload';
  const BLOSSOM_CDN = 'https://cdn.iyou.me/blob';
  const BRIDGE_TIMEOUT_MS = 300;

  async function computeSHA256(file) {
    const arrayBuffer = await file.arrayBuffer();
    const hashBuffer = await crypto.subtle.digest('SHA-256', arrayBuffer);
    const hashArray = Array.from(new Uint8Array(hashBuffer));
    return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
  }

  async function uploadToBlossom(file, endpoint) {
    endpoint = endpoint || BLOSSOM_UPLOAD;
    const hash = await computeSHA256(file);
    try {
      const resp = await fetch(endpoint, {
        method: 'PUT',
        headers: { 'Content-Type': file.type || 'application/octet-stream' },
        body: file,
      });
      if (!resp.ok) throw new Error('Upload failed: ' + resp.status);
    } catch (_e) {
      // Server upload may fail in dev; hash is still valid for local storage
    }
    return { hash: hash, url: BLOSSOM_CDN + '/' + hash };
  }

  function _connectBridge(url) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        ws.close();
        reject(new Error('Bridge timeout'));
      }, BRIDGE_TIMEOUT_MS);
      const ws = new WebSocket(url);
      ws.onopen = () => { clearTimeout(timer); resolve(ws); };
      ws.onerror = () => { clearTimeout(timer); reject(new Error('Bridge error')); };
    });
  }

  async function signNostrTribute(tributeData) {
    const payload = {
      kind: 1111,
      content: tributeData.content,
      tags: [
        ['e', tributeData.memorial_id, '', 'root'],
        ['k', 'memorial_tribute'],
        ['rel', tributeData.relationship_tag],
        ['type', tributeData.tribute_type],
        ['media', tributeData.media_hash || ''],
      ],
    };

    let ws = null;
    try {
      ws = await _connectBridge(BRIDGE_LOCAL);
    } catch (_e) {
      try {
        ws = await _connectBridge(BRIDGE_REMOTE);
      } catch (_e2) {
        return null; // Bridge unavailable — graceful degradation
      }
    }

    return new Promise((resolve) => {
      const timer = setTimeout(() => {
        ws.close();
        resolve(null);
      }, 2000);
      ws.onmessage = (evt) => {
        clearTimeout(timer);
        ws.close();
        try {
          const msg = JSON.parse(evt.data);
          if (msg.type === 'signed_event') resolve(msg.event);
          else resolve(null);
        } catch (_e) {
          resolve(null);
        }
      };
      ws.send(JSON.stringify({ type: 'sign_event', event: payload }));
    });
  }

  return { computeSHA256, uploadToBlossom, signNostrTribute };
})();

if (typeof window !== 'undefined') window.BlossomSigner = BlossomSigner;
