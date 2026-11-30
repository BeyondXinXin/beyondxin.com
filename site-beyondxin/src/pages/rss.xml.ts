import rss from '@astrojs/rss'
import { site } from '~/config'
import { getBlogPosts } from '~/utils/blog'

export async function GET() {
  const posts = await getBlogPosts()

  return rss({
    title: site.name,
    description: `${site.name}的博客与读书笔记`,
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
