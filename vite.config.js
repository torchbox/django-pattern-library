import { defineConfig } from 'vite';

export default defineConfig({
    base: './',
    build: {
        // Vite 8's baseline with the project's Safari and iOS 14 minimum.
        target: ['chrome111', 'edge111', 'firefox114', 'safari14', 'ios14'],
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
