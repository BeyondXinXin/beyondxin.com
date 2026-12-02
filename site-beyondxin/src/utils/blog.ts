import { getCollection } from 'astro:content'

export function getPublishedBlogEntries() {
  return getCollection('blog', ({ data }) => !data.hidden)
}

export async function getBlogPosts() {
  const posts = await getPublishedBlogEntries()
  return posts
    .map((post) => ({
      title: post.data.title,
      pubDate: post.data.pubDate,
      url: `/blog/${toBlogSlug(post.id)}/`,
    }))
    .sort((a, b) => b.pubDate.getTime() - a.pubDate.getTime())
}

export function toBlogSlug(id: string) {
  const parts = id.split('/')
  const year = parts.length > 1 ? parts.shift() : undefined
  const filename = parts.join('/')
  const slug = filename
    .toLocaleLowerCase('zh-CN')
    .replace(/\s+/g, '-')
    .replace(/[^\p{Letter}\p{Number}-]/gu, '')

  return year === '2026' || !year ? slug : `${year}/${slug}`
}
