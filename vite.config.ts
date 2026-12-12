import { defineConfig } from 'vite';

export default defineConfig({
    base: './',
    build: {
        target: ['chrome111', 'edge111', 'firefox153', 'safari26.6', 'ios26.6'],
        outDir: 'pattern_library/static/pattern_library/dist',
        emptyOutDir: true,
        lib: {
            entry: 'pattern_library/static/pattern_library/src/ts/app.ts',
            formats: ['iife'],
            name: 'PatternLibrary',
            fileName: () => 'bundle.js',
            cssFileName: 'bundle',
        },
    },
});
