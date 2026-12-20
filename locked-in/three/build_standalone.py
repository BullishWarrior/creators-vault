# Inlines three.js, GLTFLoader and the Blender GLB into one self-contained HTML (for the artifact).
# Usage: python build_standalone.py <path to three.min.js> <out.html>
import sys, re
three, out = sys.argv[1], sys.argv[2]
s = open('index.html').read()
inl = lambda p: open(p).read().replace('</script', '<\\/script')
s = s.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>', '<script>' + inl(three) + '</script>')
s = s.replace('<script src="gltfloader.js"></script>', '<script>' + inl('gltfloader.js') + '</script>')
s = s.replace('<script src="max_glb.js"></script>', '<script>' + inl('max_glb.js') + '</script>')
open(out, 'w').write(s)
