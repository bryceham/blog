export function toPlainText(markdown: string): string {
	return markdown
		.replace(/```[\s\S]*?```/g, ' ')
		.replace(/<[^>]+>/g, ' ')
		.replace(/!\[.*?\]\(.*?\)/g, ' ')
		.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
		.replace(/^#{1,6}\s+/gm, '')
		.replace(/^[-*_]{3,}$/gm, ' ')
		.replace(/^[-*+]\s+/gm, '')
		.replace(/[*_~`>]/g, '')
		.replace(/\s+/g, ' ')
		.trim();
}

export function getExcerpt(plainText: string, maxLength = 180): string {
	if (plainText.length <= maxLength) return plainText;
	const truncated = plainText.slice(0, maxLength);
	const lastSpace = truncated.lastIndexOf(' ');
	return `${truncated.slice(0, lastSpace > 0 ? lastSpace : maxLength)}…`;
}

export function getReadingTime(plainText: string): number {
	const words = plainText.split(' ').filter(Boolean).length;
	return Math.max(1, Math.round(words / 200));
}
