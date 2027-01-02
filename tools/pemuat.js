// GLTFLoader for web/pakai.js: reads the pictures inside a model with <img> instead of fetch.
import { TextureLoader } from 'three';
import { GLTFLoader as Loader } from 'three/addons/loaders/GLTFLoader.js';

export class GLTFLoader extends Loader {
  constructor(manager) {
    super(manager);
    this.register((parser) => { parser.textureLoader = new TextureLoader(parser.options.manager); return { name: 'gambar' }; });
  }
}
