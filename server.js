import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { extname, join } from 'node:path';

const DIST_DIR = new URL('./dist/', import.meta.url).pathname;
const PORT = process.env.PORT || 3000;

const MIME_TYPES = {
	'.html': 'text/html; charset=utf-8',
	'.js': 'text/javascript; charset=utf-8',
	'.css': 'text/css; charset=utf-8',
	'.json': 'application/json; charset=utf-8',
	'.xml': 'application/xml; charset=utf-8',
	'.txt': 'text/plain; charset=utf-8',
	'.svg': 'image/svg+xml',
	'.png': 'image/png',
	'.jpg': 'image/jpeg',
	'.jpeg': 'image/jpeg',
	'.webp': 'image/webp',
	'.ico': 'image/x-icon',
	'.woff': 'font/woff',
	'.woff2': 'font/woff2',
};

async function resolveFile(pathname) {
	let decoded;
	try {
		decoded = decodeURIComponent(pathname);
	} catch {
		return null;
	}

	let filePath = join(DIST_DIR, decoded);
	if (!filePath.startsWith(DIST_DIR)) {
		return null;
	}

	try {
		const stats = await stat(filePath);
		if (stats.isDirectory()) {
			filePath = join(filePath, 'index.html');
			await stat(filePath);
		}
		return filePath;
	} catch {
		return null;
	}
}

const server = createServer(async (req, res) => {
	const url = new URL(req.url, `http://${req.headers.host}`);
	let filePath = await resolveFile(url.pathname);
	let statusCode = 200;

	if (!filePath) {
		filePath = join(DIST_DIR, '404.html');
		statusCode = 404;
	}

	try {
		const data = await readFile(filePath);
		res.statusCode = statusCode;
		res.setHeader('Content-Type', MIME_TYPES[extname(filePath)] || 'application/octet-stream');
		res.end(data);
	} catch {
		res.statusCode = 500;
		res.end('Internal Server Error');
	}
});

server.listen(PORT, () => {
	console.log(`Serving dist/ on port ${PORT}`);
});
