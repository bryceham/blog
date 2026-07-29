import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';
import { toPlainText, getExcerpt } from '../lib/text';

export async function GET(context) {
	const posts = (await getCollection('blog')).sort(
		(a, b) => b.data.date.valueOf() - a.data.date.valueOf()
	);
	return rss({
		title: "Madeleine Ham's Blog",
		description: 'Personal blog and thoughts.',
		site: context.site,
		items: posts.map((post) => ({
			title: post.data.title,
			pubDate: post.data.date,
			description: post.data.description ?? getExcerpt(toPlainText(post.body)),
			author: post.data.author,
			link: `/${post.data.url || post.slug}/`,
		})),
	});
}
