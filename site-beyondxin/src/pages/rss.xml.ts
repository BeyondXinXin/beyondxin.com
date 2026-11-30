import rss from '@astrojs/rss'
import { site } from '~/config'
import { getBlogPosts } from '~/utils/blog'

export async function GET() {
  const posts = await getBlogPosts()

  return rss({
    title: site.name,
    description: '记录一个普通程序员的创作、思考和生活。写技术、写工作、写副业，也写一个普通人如何在现实里慢慢往前走。',
    site: site.url,
    xmlns: { atom: 'http://www.w3.org/2005/Atom' },
    customData: [
      '<language>zh-cn</language>',
      `<atom:link href="${new URL('/rss.xml', site.url)}" rel="self" type="application/rss+xml" />`,
    ].join(''),
    items: posts.map(({ title, pubDate, url }) => ({
      title,
      pubDate,
      link: url,
      categories: ['博客'],
    })),
  })
}
