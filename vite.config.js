import browserslistToEsbuild from 'browserslist-to-esbuild';
import { defineConfig } from 'vite';

export default defineConfig({
    base: './',
    build: {
        target: browserslistToEsbuild(),
        outDir: 'pattern_library/static/pattern_library/dist',
        emptyOutDir: true,
        lib: {
            entry: 'pattern_library/static/pattern_library/src/js/app.js',
            formats: ['iife'],
            name: 'PatternLibrary',
            fileName: () => 'bundle.js',
        },
    },
});
