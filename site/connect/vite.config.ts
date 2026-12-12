import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { resolve } from 'node:path'

export default defineConfig({
  root: __dirname,
  base: './',
  publicDir: resolve(__dirname, '../duet/public'),
  plugins: [react()],
  build: { outDir: process.env.OUT ?? 'dist', emptyOutDir: true },
})
