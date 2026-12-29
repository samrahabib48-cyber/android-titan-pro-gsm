/**
 * Android Titan Pro GSM Suite v6.1 — Direct WebUSB ADB & Fastboot Engine
 * Pure JavaScript (zero external dependencies, 100% offline PWA compatible).
 * Lets Chrome on Android communicate directly with a target phone over OTG cable
 * without Termux, root, or a PC!
 */

(function (global) {
  'use strict';

  // ADB Command Constants (Little-Endian ASCII)
  const A_SYNC = 0x434e5953;
  const A_CNXN = 0x4e584e43;
  const A_AUTH = 0x48545541;
  const A_OPEN = 0x4e45504f;
  const A_OKAY = 0x59414b4f;
  const A_CLSE = 0x45534c43;
  const A_WRTE = 0x45545257;

  const A_AUTH_TOKEN = 1;
  const A_AUTH_SIGNATURE = 2;
  const A_AUTH_RSAPUBLICKEY = 3;

  const ADB_VERSION = 0x01000001;
  const ADB_MAX_DATA = 256 * 1024;
  const KEY_STORAGE_NAME = 'titan_adb_rsa_jwk_v1';

  // EMSA-PKCS1-v1_5 DER DigestInfo prefix for SHA-1 (15 bytes)
  const SHA1_DIGEST_INFO = new Uint8Array([
    0x30, 0x21, 0x30, 0x09, 0x06, 0x05, 0x2b, 0x0e,
    0x03, 0x02, 0x1a, 0x05, 0x00, 0x04, 0x14,
  ]);

  // -----------------------------------------------------------------------
  // Base64 / Base64URL & BigInt Math Helpers
  // -----------------------------------------------------------------------
  function b64urlToBytes(b64u) {
    const pad = '='.repeat((4 - (b64u.length % 4)) % 4);
    const b64 = (b64u + pad).replace(/-/g, '+').replace(/_/g, '/');
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function bytesToB64(u8) {
    let bin = '';
    for (let i = 0; i < u8.length; i++) bin += String.fromCharCode(u8[i]);
    return btoa(bin);
  }

  function bytesToBigIntBE(u8) {
    let v = 0n;
    for (let i = 0; i < u8.length; i++) v = (v << 8n) | BigInt(u8[i]);
    return v;
  }

  function bigIntToBytesBE(v, length) {
    const out = new Uint8Array(length);
    let x = v;
    for (let i = length - 1; i >= 0; i--) {
      out[i] = Number(x & 0xffn);
      x >>= 8n;
    }
    return out;
  }

  function writeBigIntLEWords(dv, byteOffset, value, numWords) {
    let x = value;
    for (let i = 0; i < numWords; i++) {
      dv.setUint32(byteOffset + i * 4, Number(x & 0xffffffffn), true);
      x >>= 32n;
    }
  }

  function modPow(base, exp, mod) {
    if (mod === 1n) return 0n;
    let result = 1n;
    let b = ((base % mod) + mod) % mod;
    let e = exp;
    while (e > 0n) {
      if (e & 1n) result = (result * b) % mod;
      e >>= 1n;
      b = (b * b) % mod;
    }
    return result;
  }

  function modInverse(a, m) {
    let t = 0n, newT = 1n;
    let r = m, newR = ((a % m) + m) % m;
    while (newR !== 0n) {
      const q = r / newR;
      [t, newT] = [newT, t - q * newT];
      [r, newR] = [newR, r - q * newR];
    }
    if (r > 1n) throw new Error('Mod inverse does not exist');
    if (t < 0n) t += m;
    return t;
  }

  // -----------------------------------------------------------------------
  // Android RSAPublicKey (524 bytes LE) & Raw SHA-1 Token PKCS#1 v1.5 Signer
  // -----------------------------------------------------------------------
  function buildAndroidRSAPublicKey(nBigInt, eNumber = 65537) {
    const numWords = 64; // 2048-bit modulus = 64 x 32-bit words
    const R32 = 1n << 32n;
    const n0 = nBigInt & 0xffffffffn;
    const n0inv = (R32 - modInverse(n0, R32)) & 0xffffffffn;
    const rr = (1n << 4096n) % nBigInt; // (2^2048)^2 mod n

    const buf = new ArrayBuffer(4 + 4 + numWords * 4 + numWords * 4 + 4);
    const dv = new DataView(buf);
    dv.setUint32(0, numWords, true);
    dv.setUint32(4, Number(n0inv), true);
    writeBigIntLEWords(dv, 8, nBigInt, numWords);
    writeBigIntLEWords(dv, 8 + numWords * 4, rr, numWords);
    dv.setUint32(8 + numWords * 8, eNumber >>> 0, true);
    return new Uint8Array(buf);
  }

  function signAdbTokenRaw(token20, dBigInt, nBigInt, modBytes = 256) {
    // Build EMSA-PKCS1-v1_5 padded message: 00 01 FF..FF 00 DigestInfo SHA1(token)
    const tLen = SHA1_DIGEST_INFO.length + token20.length; // 35 bytes
    const psLen = modBytes - tLen - 3;
    if (psLen < 8) throw new Error('Modulus too short');
    const em = new Uint8Array(modBytes);
    em[0] = 0x00;
    em[1] = 0x01;
    em.fill(0xff, 2, 2 + psLen);
    em[2 + psLen] = 0x00;
    em.set(SHA1_DIGEST_INFO, 3 + psLen);
    em.set(token20, 3 + psLen + SHA1_DIGEST_INFO.length);
    const m = bytesToBigIntBE(em);
    const s = modPow(m, dBigInt, nBigInt);
    return bigIntToBytesBE(s, modBytes);
  }

  async function getOrCreateAdbKey() {
    try {
      const saved = global.localStorage && global.localStorage.getItem(KEY_STORAGE_NAME);
      if (saved) {
        const jwk = JSON.parse(saved);
        if (jwk && jwk.n && jwk.d && jwk.e) return jwk;
      }
    } catch (_) {}

    const pair = await global.crypto.subtle.generateKey(
      {
        name: 'RSASSA-PKCS1-v1_5',
        modulusLength: 2048,
        publicExponent: new Uint8Array([1, 0, 1]),
        hash: 'SHA-1',
      },
      true,
      ['sign', 'verify']
    );
    const jwk = await global.crypto.subtle.exportKey('jwk', pair.privateKey);
    try {
      if (global.localStorage) global.localStorage.setItem(KEY_STORAGE_NAME, JSON.stringify(jwk));
    } catch (_) {}
    return jwk;
  }

  // -----------------------------------------------------------------------
  // ADB Packet Checksum (unsigned 32-bit byte sum) & Framing
  // -----------------------------------------------------------------------
  function adbChecksum(u8) {
    let sum = 0;
    for (let i = 0; i < u8.length; i++) sum = (sum + u8[i]) >>> 0;
    return sum >>> 0;
  }

  function encodeAdbPacket(cmd, arg0, arg1, payloadBytes) {
    const payload = payloadBytes || new Uint8Array(0);
    const hdr = new ArrayBuffer(24);
    const dv = new DataView(hdr);
    dv.setUint32(0, cmd >>> 0, true);
    dv.setUint32(4, arg0 >>> 0, true);
    dv.setUint32(8, arg1 >>> 0, true);
    dv.setUint32(12, payload.length >>> 0, true);
    dv.setUint32(16, adbChecksum(payload), true);
    dv.setUint32(20, (cmd ^ 0xffffffff) >>> 0, true);
    return { header: new Uint8Array(hdr), payload };
  }

  function findUsbInterface(device, protocolCode) {
    for (const cfg of device.configurations) {
      for (const iface of cfg.interfaces) {
        for (const alt of iface.alternates) {
          if (
            alt.interfaceClass === 0xff &&
            alt.interfaceSubclass === 0x42 &&
            alt.interfaceProtocol === protocolCode
          ) {
            const epIn = alt.endpoints.find((e) => e.direction === 'in' && e.type === 'bulk');
            const epOut = alt.endpoints.find((e) => e.direction === 'out' && e.type === 'bulk');
            if (epIn && epOut) {
              return { configValue: cfg.configurationValue, interfaceNumber: iface.interfaceNumber, alternateSetting: alt.alternateSetting, epIn, epOut };
            }
          }
        }
      }
    }
    return null;
  }

  function concatU8(arrays) {
    const total = arrays.reduce((s, a) => s + a.length, 0);
    const out = new Uint8Array(total);
    let p = 0;
    for (const a of arrays) { out.set(a, p); p += a.length; }
    return out;
  }

  const encoder = new TextEncoder();
  const decoder = new TextDecoder('utf-8', { fatal: false });

  // -----------------------------------------------------------------------
  // Direct WebUSB ADB Transport Class
  // -----------------------------------------------------------------------
  class WebUsbAdbClient {
    constructor(device, usbInfo, onLog) {
      this.device = device;
      this.usbInfo = usbInfo;
      this.onLog = onLog || (() => {});
      this.connected = false;
      this.maxData = 4096;
      this.banner = '';
      this.nextLocalId = 1;
      this._busy = false;
      this._rxQueue = [];
      this._rxWaiters = [];
      this._closed = false;
      this._streams = new Map(); // localId -> stream state
    }

    async _sendPacket(cmd, arg0, arg1, data) {
      const payload = typeof data === 'string' ? encoder.encode(data) : (data || new Uint8Array(0));
      const { header, payload: p } = encodeAdbPacket(cmd, arg0, arg1, payload);
      const ep = this.usbInfo.epOut.endpointNumber;
      const pktSz = this.usbInfo.epOut.packetSize || 512;

      await this.device.transferOut(ep, header);
      if (p.length > 0) {
        await this.device.transferOut(ep, p);
        if (p.length % pktSz === 0) {
          // ZLP required by Android adbd USB gadget for exact-multiple writes
          await this.device.transferOut(ep, new Uint8Array(0));
        }
      }
    }

    async _readExact(numBytes) {
      const ep = this.usbInfo.epIn.endpointNumber;
      const chunks = [];
      let got = 0;
      while (got < numBytes) {
        const ask = Math.max(numBytes - got, 512);
        const res = await this.device.transferIn(ep, ask);
        if (res.status !== 'ok') {
          throw new Error(`USB transferIn status: ${res.status}`);
        }
        if (!res.data || res.data.byteLength === 0) continue;
        const arr = new Uint8Array(res.data.buffer, res.data.byteOffset, res.data.byteLength);
        chunks.push(arr);
        got += arr.length;
      }
      const full = concatU8(chunks);
      if (full.length > numBytes) {
        // Store leftover bytes for subsequent read
        this._leftover = full.subarray(numBytes);
        return full.subarray(0, numBytes);
      }
      return full;
    }

    async _readBytes(numBytes) {
      if (numBytes === 0) return new Uint8Array(0);
      const chunks = [];
      let need = numBytes;
      if (this._leftover && this._leftover.length > 0) {
        if (this._leftover.length >= need) {
          const slice = this._leftover.subarray(0, need);
          this._leftover = this._leftover.length > need ? this._leftover.subarray(need) : null;
          return slice;
        }
        chunks.push(this._leftover);
        need -= this._leftover.length;
        this._leftover = null;
      }
      if (need > 0) {
        chunks.push(await this._readExact(need));
      }
      return concatU8(chunks);
    }

    async _readPacket() {
      const hdr = await this._readBytes(24);
      const dv = new DataView(hdr.buffer, hdr.byteOffset, hdr.byteLength);
      const cmd = dv.getUint32(0, true);
      const arg0 = dv.getUint32(4, true);
      const arg1 = dv.getUint32(8, true);
      const len = dv.getUint32(12, true);
      const magic = dv.getUint32(20, true);
      if (((cmd ^ 0xffffffff) >>> 0) !== magic) {
        throw new Error(`Invalid ADB packet magic: 0x${cmd.toString(16)}`);
      }
      const data = len > 0 ? await this._readBytes(len) : new Uint8Array(0);
      return { cmd, arg0, arg1, data };
    }

    async connect() {
      this._leftover = null;
      if (!this.device.opened) await this.device.open();
      if (!this.device.configuration || this.device.configuration.configurationValue !== this.usbInfo.configValue) {
        await this.device.selectConfiguration(this.usbInfo.configValue);
      }
      await this.device.claimInterface(this.usbInfo.interfaceNumber);
      if (this.usbInfo.alternateSetting !== 0) {
        await this.device.selectAlternateInterface(this.usbInfo.interfaceNumber, this.usbInfo.alternateSetting);
      }

      const jwk = await getOrCreateAdbKey();
      const nBig = bytesToBigIntBE(b64urlToBytes(jwk.n));
      const dBig = bytesToBigIntBE(b64urlToBytes(jwk.d));
      const rsaPubBytes = buildAndroidRSAPublicKey(nBig, 65537);
      const pubKeyStr = bytesToB64(rsaPubBytes) + ' titanpro@webusb\0';

      this.onLog('[WebUSB ADB] Sending A_CNXN handshake...', 'CMD');
      await this._sendPacket(A_CNXN, ADB_VERSION, ADB_MAX_DATA, 'host::features=shell_v2,cmd\0');

      let sentSignature = false;
      let sentPubKey = false;

      for (let attempt = 0; attempt < 20; attempt++) {
        const pkt = await this._readPacket();

        if (pkt.cmd === A_CNXN) {
          this.maxData = Math.min(ADB_MAX_DATA, pkt.arg1 || 4096);
          this.banner = decoder.decode(pkt.data).replace(/\0+$/, '');
          this.connected = true;
          this.onLog(`[WebUSB ADB] CONNECTED! ${this.banner}`, 'SUCCESS');
          return this.banner;
        }

        if (pkt.cmd === A_AUTH && pkt.arg0 === A_AUTH_TOKEN) {
          if (!sentSignature) {
            sentSignature = true;
            this.onLog('[WebUSB ADB] Signing auth token with RSA-2048 key...', 'INFO');
            const sig = signAdbTokenRaw(pkt.data, dBig, nBig, 256);
            await this._sendPacket(A_AUTH, A_AUTH_SIGNATURE, 0, sig);
          } else if (!sentPubKey) {
            sentPubKey = true;
            this.onLog('📱 [مطلوب موافقتك الآن] اضغط "السماح / Allow" على رسالة تصحيح USB في شاشة الهاتف المتصل عبر OTG!', 'WARN');
            await this._sendPacket(A_AUTH, A_AUTH_RSAPUBLICKEY, 0, pubKeyStr);
          } else {
            throw new Error('تم رفض صلاحية تصحيح USB من شاشة الهاتف.');
          }
          continue;
        }

        throw new Error(`Unexpected ADB response during handshake: 0x${pkt.cmd.toString(16)}`);
      }
      throw new Error('ADB handshake timed out.');
    }

    async _openAndReadAll(service) {
      if (!this.connected) throw new Error('ADB device not connected');
      if (this._busy) {
        // Simple FIFO serialization avoids interleaved transferIn reads
        while (this._busy) await new Promise((r) => setTimeout(r, 25));
      }
      this._busy = true;
      const localId = this.nextLocalId++;
      let remoteId = 0;
      const chunks = [];
      try {
        await this._sendPacket(A_OPEN, localId, 0, service + '\0');
        while (true) {
          const pkt = await this._readPacket();
          if (pkt.cmd === A_OKAY && pkt.arg1 === localId) {
            remoteId = pkt.arg0;
            continue;
          }
          if (pkt.cmd === A_WRTE && pkt.arg1 === localId) {
            remoteId = pkt.arg0;
            if (pkt.data.length > 0) chunks.push(pkt.data);
            await this._sendPacket(A_OKAY, localId, remoteId);
            continue;
          }
          if (pkt.cmd === A_CLSE && pkt.arg1 === localId) {
            if (remoteId) {
              try { await this._sendPacket(A_CLSE, localId, remoteId); } catch (_) {}
            }
            break;
          }
          // Ignore stale packets from previously closed streams
        }
        return decoder.decode(concatU8(chunks));
      } finally {
        this._busy = false;
      }
    }

    async shell(cmd) {
      return this._openAndReadAll('shell:' + cmd);
    }

    async reboot(mode) {
      const m = (!mode || mode === 'system') ? '' : (mode === 'fastbootd' ? 'fastboot' : mode);
      try {
        return await this._openAndReadAll('reboot:' + m);
      } catch (e) {
        // Device disconnects USB immediately upon reboot — that's expected!
        return 'Reboot command sent.';
      }
    }

    async disconnect() {
      this.connected = false;
      try { await this.device.releaseInterface(this.usbInfo.interfaceNumber); } catch (_) {}
      try { await this.device.close(); } catch (_) {}
    }
  }

  // -----------------------------------------------------------------------
  // Direct WebUSB Fastboot Transport Class
  // -----------------------------------------------------------------------
  class WebUsbFastbootClient {
    constructor(device, usbInfo, onLog) {
      this.device = device;
      this.usbInfo = usbInfo;
      this.onLog = onLog || (() => {});
      this.connected = false;
    }

    async connect() {
      if (!this.device.opened) await this.device.open();
      if (!this.device.configuration || this.device.configuration.configurationValue !== this.usbInfo.configValue) {
        await this.device.selectConfiguration(this.usbInfo.configValue);
      }
      await this.device.claimInterface(this.usbInfo.interfaceNumber);
      this.connected = true;
      this.onLog(`[WebUSB Fastboot] Connected to ${this.device.productName || 'Fastboot Device'}`, 'SUCCESS');
    }

    async command(cmd) {
      const outEp = this.usbInfo.epOut.endpointNumber;
      const inEp = this.usbInfo.epIn.endpointNumber;
      await this.device.transferOut(outEp, encoder.encode(cmd));
      const info = [];
      while (true) {
        const res = await this.device.transferIn(inEp, 512);
        if (res.status !== 'ok') throw new Error(`Fastboot USB error: ${res.status}`);
        const text = decoder.decode(res.data);
        const tag = text.slice(0, 4);
        const msg = text.slice(4);
        if (tag === 'INFO') { info.push(msg); }
        else if (tag === 'OKAY') { return { ok: true, msg, info }; }
        else if (tag === 'FAIL') { return { ok: false, msg, info }; }
        else { return { ok: true, msg: text, info }; }
      }
    }

    async disconnect() {
      this.connected = false;
      try { await this.device.releaseInterface(this.usbInfo.interfaceNumber); } catch (_) {}
      try { await this.device.close(); } catch (_) {}
    }
  }

  // Expose helper API
  global.TitanWebUSB = {
    WebUsbAdbClient,
    WebUsbFastbootClient,
    findUsbInterface,
    buildAndroidRSAPublicKey,
    signAdbTokenRaw,
    encodeAdbPacket,
    adbChecksum,
    b64urlToBytes,
    bytesToBigIntBE,
    modInverse,
    ADB_PROTO: 0x01,
    FASTBOOT_PROTO: 0x03,
  };
})(typeof window !== 'undefined' ? window : globalThis);
