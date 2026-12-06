// Local stand-in, not Transbank. /__qa/* only seeds and inspects synthetic cases.
const http = require('node:http');
const prefix = 'webpay-reconciliation:';
const send = (res, status, body) => {
  res.writeHead(status, {'Content-Type': 'application/json'});
  res.end(JSON.stringify(body));
};
http.createServer(async (req, res) => {
  try {
    const path = new URL(req.url, 'http://localhost').pathname;
    if (req.method === 'POST' && path === '/__qa/transactions') {
      let seed = req.body;
      if (!seed) {
        let text = '';
        for await (const chunk of req) text += chunk;
        seed = JSON.parse(text);
      }
      await pm.state.set(prefix + seed.token, {...seed, gets: 0, puts: 0});
      return send(res, 201, {seeded: true});
    }
    const match = path.match(/^\/(transactions|__qa\/transactions)\/([^/]+)$/);
    if (!match) return send(res, 501, {error: 'Not modeled by this simulation'});
    const key = prefix + decodeURIComponent(match[2]);
    const state = await pm.state.get(key);
    if (!state) return send(res, 404, {error: 'Unknown synthetic transaction'});
    if (match[1] === '__qa/transactions' && req.method === 'GET') {
      return send(res, 200, {gets: state.gets, puts: state.puts});
    }
    if (req.method === 'GET') {
      state.gets++;
      await pm.state.set(key, state);
      return send(res, state.getStatus || 200, state.response);
    }
    if (req.method === 'PUT') {
      state.puts++;
      if (!state.commitStatus) state.response.status = 'AUTHORIZED';
      await pm.state.set(key, state);
      return send(res, state.commitStatus || 200, state.response);
    }
    return send(res, 501, {error: 'Not modeled by this simulation'});
  } catch (error) {
    console.error('Synthetic Webpay handler:', error.message);
    return send(res, 500, {error: 'Invalid simulation request'});
  }
}).listen(process.env.PORT || 55442);
