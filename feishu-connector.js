// Feishu WebSocket Connector for OpenClaw External Channel
// Uses Feishu SDK to maintain WebSocket connection

const WebSocket = require('ws');
const crypto = require('crypto');

class FeishuConnector {
  constructor(config) {
    this.appId = config.appId;
    this.appSecret = config.appSecret;
    this.domain = config.domain || 'feishu';
    this.baseUrl = this.domain === 'lark' 
      ? 'https://open.larksuite.com' 
      : 'https://open.feishu.cn';
    this.wsUrl = this.domain === 'lark'
      ? 'wss://ws.larksuite.com/ws'
      : 'wss://ws.feishu.cn/ws';
    this.gatewayUrl = config.gatewayUrl || 'http://localhost:18789';
    this.gatewayToken = config.gatewayToken;
    this.ws = null;
    this.reconnectInterval = 5000;
    this.heartbeatInterval = null;
  }

  async getTenantAccessToken() {
    const response = await fetch(`${this.baseUrl}/open-apis/auth/v3/tenant_access_token/internal`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        app_id: this.appId,
        app_secret: this.appSecret
      })
    });
    const data = await response.json();
    if (data.code !== 0) {
      throw new Error(`Failed to get token: ${data.msg}`);
    }
    return data.tenant_access_token;
  }

  async connect() {
    try {
      const token = await this.getTenantAccessToken();
      console.log('[Feishu] Got tenant access token');

      const wsUrl = `${this.wsUrl}?app_id=${this.appId}&tenant_access_token=${token}`;
      
      this.ws = new WebSocket(wsUrl);

      this.ws.on('open', () => {
        console.log('[Feishu] WebSocket connected');
        this.startHeartbeat();
      });

      this.ws.on('message', async (data) => {
        try {
          const event = JSON.parse(data.toString());
          await this.handleEvent(event);
        } catch (err) {
          console.error('[Feishu] Error handling message:', err);
        }
      });

      this.ws.on('close', () => {
        console.log('[Feishu] WebSocket closed, reconnecting...');
        this.stopHeartbeat();
        setTimeout(() => this.connect(), this.reconnectInterval);
      });

      this.ws.on('error', (err) => {
        console.error('[Feishu] WebSocket error:', err);
      });

    } catch (err) {
      console.error('[Feishu] Connection failed:', err);
      setTimeout(() => this.connect(), this.reconnectInterval);
    }
  }

  startHeartbeat() {
    this.heartbeatInterval = setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        this.ws.send(JSON.stringify({ ping: Date.now() }));
      }
    }, 30000);
  }

  stopHeartbeat() {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
      this.heartbeatInterval = null;
    }
  }

  async handleEvent(event) {
    // Skip non-message events
    if (event.type !== 'im.message.receive_v1') return;

    const message = event.event?.message;
    if (!message) return;

    const payload = {
      channel: 'feishu',
      type: 'message',
      from: {
        id: event.event.sender?.sender_id?.open_id,
        name: event.event.sender?.sender_type
      },
      chat: {
        id: message.chat_id,
        type: message.chat_type  // 'p2p' or 'group'
      },
      message: {
        id: message.message_id,
        content: this.parseContent(message),
        type: message.message_type
      },
      raw: event
    };

    // Forward to OpenClaw Gateway
    try {
      const response = await fetch(`${this.gatewayUrl}/v1/messages`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${this.gatewayToken}`
        },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        console.error('[Feishu] Failed to forward message:', await response.text());
      }
    } catch (err) {
      console.error('[Feishu] Error forwarding message:', err);
    }
  }

  parseContent(message) {
    if (message.content) {
      try {
        const content = JSON.parse(message.content);
        return content.text || content.image_key || JSON.stringify(content);
      } catch {
        return message.content;
      }
    }
    return '';
  }
}

// Start connector
const config = {
  appId: process.env.FEISHU_APP_ID,
  appSecret: process.env.FEISHU_APP_SECRET,
  domain: process.env.FEISHU_DOMAIN || 'feishu',
  gatewayUrl: process.env.OPENCLAW_GATEWAY_URL || 'http://localhost:18789',
  gatewayToken: process.env.OPENCLAW_GATEWAY_TOKEN
};

if (!config.appId || !config.appSecret) {
  console.error('Please set FEISHU_APP_ID and FEISHU_APP_SECRET environment variables');
  process.exit(1);
}

const connector = new FeishuConnector(config);
connector.connect();

console.log('[Feishu] Connector started');
