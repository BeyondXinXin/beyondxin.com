import { defineCollection } from 'astro:content'
import { glob } from 'astro/loaders'
import { z } from 'astro/zod'

const blog = defineCollection({
  loader: glob({ pattern: ['**/*.md', '!**/[Uu][Nn][Tt][Ii][Tt][Ll][Ee][Dd].md'], base: '../MyNote/_Blog' }),
  schema: z.object({
    title: z.string(),
    pubDate: z.coerce.date(),
    hidden: z.boolean().default(false),
  }),
})

export const collections = { blog }
