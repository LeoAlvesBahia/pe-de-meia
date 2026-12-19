import { defineConfig } from 'orval'

export default defineConfig({
  api: {
    input: 'http://127.0.0.1:8000/openapi.json',
    output: {
      target: './src/api.ts',
      client: 'fetch',
      baseUrl: '/api',
    },
  },
})
