import { defineCollection, z } from 'astro:content';

const blog = defineCollection({
    type: 'content',
    schema: ({ image }) => z.object({
        title: z.string(),
        description: z.string().optional(),
        date: z.date().or(z.string().transform((str) => new Date(str))),
        author: z.string().default('Madeleine Ham'),
        image: image().or(z.string()).optional(),
        category: z.string().optional(),
        originalPublication: z.object({
            name: z.string(),
            url: z.string().url().optional(),
        }).optional(),
        related: z.array(z.string()).optional(),
        url: z.string().optional(),
        number: z.number().optional(),
        year: z.number().optional(),
    }),
});

export const collections = { blog };
