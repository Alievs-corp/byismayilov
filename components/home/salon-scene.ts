import {
  AddEquation,
  AdditiveBlending,
  Box3,
  BufferAttribute,
  BufferGeometry,
  ClampToEdgeWrapping,
  Color,
  CustomBlending,
  DoubleSide,
  GLSL3,
  Group,
  LinearFilter,
  LinearMipmapLinearFilter,
  LinearSRGBColorSpace,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  NoColorSpace,
  OneMinusSrcAlphaFactor,
  PerspectiveCamera,
  PlaneGeometry,
  RepeatWrapping,
  Scene,
  ShaderMaterial,
  SRGBColorSpace,
  SrcAlphaFactor,
  Texture,
  Vector2,
  Vector3,
  WebGLRenderer,
  WebGLRenderTarget,
} from "three";

import { verticalFov } from "@/lib/motion/salon-lens";
import { spline } from "@/lib/motion/spline";

import { fragmentShader, vertexShader } from "./salon-shaders";

type Triple = [number, number, number];
type StreamName = "position" | "normal" | "tile" | "light" | "colour";

type SceneMaterial = {
  color?: string;
  light?: number;
  shine?: number;
  metal?: number;
  rough?: number;
  floor?: number;
  glass?: number;
  mirror?: boolean;
  map?: string;
};

type SceneGroup = {
  zone: string;
  material: string;
  kind: "map" | "vertex" | "plain";
  vertices: number;
  low: Triple;
  size: Triple;
  tile?: [number, number];
  streams: Partial<Record<StreamName, number>>;
  index: [offset: number, count: number];
};

type SceneFile = {
  bytes: number;
  range: number;
  camera: { fov: number; keys: { at: number; eye: Triple; look: Triple }[] };
  materials: Record<string, SceneMaterial>;
  groups: SceneGroup[];
};

export type SalonScene = {
  render: (progress: number) => void;
  resize: (width: number, height: number, ratio: number) => void;
  dispose: () => void;
};

const widths: Record<StreamName, number> = { position: 3, normal: 3, tile: 2, light: 2, colour: 3 };
const warmUpStep = 3;
const longestTaskMs = 6;
const mirrorScale = { fine: 0.5, coarse: 0.34 };
const neonGlow = { centre: [-11.44, 2.27, -23.11] as Triple, width: 2.6, height: 1.184 };

function unpack16(bytes: Uint8Array, offset: number, count: number, width: number) {
  const total = count * width;
  const result = new Uint16Array(total);
  for (let axis = 0; axis < width; axis += 1) {
    let value = 0;
    const start = offset + axis * count;
    for (let index = 0; index < count; index += 1) {
      value = (value + bytes[start + index]! + (bytes[start + total + index]! << 8)) & 0xffff;
      result[index * width + axis] = value;
    }
  }
  return result;
}

function unpack32(bytes: Uint8Array, offset: number, count: number, wide: boolean) {
  const result = wide ? new Uint32Array(count) : new Uint16Array(count);
  let value = 0;
  for (let index = 0; index < count; index += 1) {
    const at = offset + index;
    value =
      (value +
        bytes[at]! +
        (bytes[at + count]! << 8) +
        (bytes[at + count * 2]! << 16) +
        (bytes[at + count * 3]! << 24)) |
      0;
    result[index] = value;
  }
  return result;
}

async function read(url: string, signal: AbortSignal) {
  const response = await fetch(url, { signal, priority: "low" } as RequestInit);
  if (!response.ok) throw new Error(`${url} answered ${response.status}`);
  return response;
}

async function readGeometry(url: string, signal: AbortSignal) {
  const response = await read(url, signal);
  if (!response.body) throw new Error("The scene has no body");
  const plain = response.body.pipeThrough(new DecompressionStream("gzip"));
  return new Uint8Array(await new Response(plain).arrayBuffer());
}

async function readTexture(url: string, signal: AbortSignal) {
  const response = await read(url, signal);
  const bitmap = await createImageBitmap(await response.blob(), {
    imageOrientation: "flipY",
    premultiplyAlpha: "none",
    colorSpaceConversion: "none",
  });
  const texture = new Texture(bitmap);
  texture.flipY = false;
  texture.colorSpace = SRGBColorSpace;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.magFilter = LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

const pause = () => new Promise<void>((resolve) => setTimeout(resolve, 0));

function breather() {
  let since = performance.now();
  return async () => {
    if (performance.now() - since < longestTaskMs) return;
    await pause();
    since = performance.now();
  };
}

function toGeometry(group: SceneGroup, bytes: Uint8Array) {
  const geometry = new BufferGeometry();
  for (const [name, offset] of Object.entries(group.streams) as [StreamName, number][]) {
    const width = widths[name];
    const values = unpack16(bytes, offset, group.vertices, width);
    const stored = name === "colour" ? Uint8Array.from(values) : values;
    geometry.setAttribute(name, new BufferAttribute(stored, width, true));
  }
  const [offset, count] = group.index;
  const index = unpack32(bytes, offset, count, group.vertices > 65535);
  geometry.setIndex(new BufferAttribute(index, 1));
  geometry.boundingBox = new Box3(new Vector3(0, 0, 0), new Vector3(1, 1, 1));
  geometry.computeBoundingSphere();
  return geometry;
}

export async function createSalonScene({
  canvas,
  base,
  coarse,
  signal,
}: {
  canvas: HTMLCanvasElement;
  base: string;
  coarse: boolean;
  signal: AbortSignal;
}): Promise<SalonScene> {
  const [file, bytes] = await Promise.all([
    read(`${base}/scene.json`, signal).then((response) => response.json() as Promise<SceneFile>),
    readGeometry(`${base}/scene.bin`, signal),
  ]);
  const names = new Set<string>(["glow-neon"]);
  for (const group of file.groups) {
    const material = file.materials[group.material];
    if (material?.map) names.add(`map-${material.map}`);
    if (material?.shine || material?.mirror) names.add(`env-${group.zone}`);
    if (group.kind === "map") names.add(`light-${group.zone}${coarse ? "-small" : ""}`);
  }
  const loaded = await Promise.all(
    [...names].map(async (name) => {
      const texture = await readTexture(`${base}/${name}.webp`, signal);
      return [name, texture] as const;
    }),
  );
  const textures = new Map(loaded);
  signal.throwIfAborted();

  const renderer = new WebGLRenderer({
    canvas,
    antialias: true,
    alpha: false,
    stencil: false,
    failIfMajorPerformanceCaveat: true,
    powerPreference: "high-performance",
  });
  renderer.debug.checkShaderErrors = process.env.NODE_ENV !== "production";
  renderer.outputColorSpace = LinearSRGBColorSpace;
  renderer.setClearColor(new Color("#d9d2cd"));
  await pause();
  const anisotropy = Math.min(renderer.capabilities.getMaxAnisotropy(), coarse ? 4 : 8);
  for (const [name, texture] of textures) {
    const repeats = name.startsWith("map-");
    texture.wrapS = repeats || name.startsWith("env-") ? RepeatWrapping : ClampToEdgeWrapping;
    texture.wrapT = repeats ? RepeatWrapping : ClampToEdgeWrapping;
    texture.anisotropy = repeats ? anisotropy : 1;
    if (name === "glow-neon") texture.colorSpace = NoColorSpace;
  }

  const mirror = new WebGLRenderTarget(4, 4, { samples: coarse ? 0 : 2, generateMipmaps: true });
  mirror.texture.minFilter = LinearMipmapLinearFilter;
  const shared = {
    range: { value: file.range },
    mirrored: { value: 1 },
    reflection: { value: mirror.texture },
    resolution: { value: new Vector2(1, 1) },
  };

  const root = new Group();
  const breathe = breather();
  const floors: Mesh[] = [];
  const materials: ShaderMaterial[] = [];

  function toMaterial(group: SceneGroup, spec: SceneMaterial) {
    const defines: Record<string, string> = {};
    const uniforms: ShaderMaterial["uniforms"] = {
      ...shared,
      tint: { value: new Color(spec.map ? "#ffffff" : (spec.color ?? "#ffffff")) },
    };
    if (spec.light !== undefined) {
      (uniforms.tint!.value as Color).multiplyScalar(Math.max(spec.light, spec.map ? 0 : 0.6));
    }
    if (spec.map) {
      defines.HAS_MAP = "";
      uniforms.map = { value: textures.get(`map-${spec.map}`) };
      uniforms.tileReach = { value: new Vector2(...(group.tile ?? [1, 1])) };
    }
    if (group.kind === "map") {
      defines.LIGHT_MAP = "";
      uniforms.lightMap = { value: textures.get(`light-${group.zone}${coarse ? "-small" : ""}`) };
    }
    if (group.kind === "vertex") defines.LIGHT_VERTEX = "";
    if (group.streams.normal !== undefined) defines.HAS_NORMAL = "";
    if (spec.shine || spec.mirror) {
      defines.SHINE = (spec.shine ?? 0.92).toFixed(3);
      if (spec.metal) defines.METAL = "";
      defines.METAL_TINT = spec.mirror ? "0.0" : "1.0";
      uniforms.envMap = { value: textures.get(`env-${group.zone}`) };
      uniforms.envLod = { value: spec.mirror ? 0 : (spec.rough ?? 0.2) * 9 };
    }
    if (spec.floor) defines.FLOOR = spec.floor.toFixed(3);
    if (spec.glass) {
      defines.GLASS = "";
      uniforms.opacity = { value: spec.glass };
    }
    const material = new ShaderMaterial({
      vertexShader,
      fragmentShader,
      defines,
      uniforms,
      glslVersion: GLSL3,
      side: DoubleSide,
    });
    if (spec.glass) {
      material.transparent = true;
      material.depthWrite = false;
      material.blending = CustomBlending;
      material.blendEquation = AddEquation;
      material.blendSrc = SrcAlphaFactor;
      material.blendDst = OneMinusSrcAlphaFactor;
    }
    materials.push(material);
    return material;
  }

  for (const group of file.groups) {
    const spec = file.materials[group.material] ?? {};
    const mesh = new Mesh(toGeometry(group, bytes), toMaterial(group, spec));
    mesh.position.set(...group.low);
    mesh.scale.set(...group.size);
    mesh.updateMatrix();
    mesh.matrixAutoUpdate = false;
    root.add(mesh);
    if (spec.floor) floors.push(mesh);
    await breathe();
  }
  const glow = new Mesh(
    new PlaneGeometry(neonGlow.width, neonGlow.height),
    new MeshBasicMaterial({
      map: textures.get("glow-neon"),
      blending: AdditiveBlending,
      depthWrite: false,
      transparent: true,
      toneMapped: false,
    }),
  );
  glow.position.set(...neonGlow.centre);
  glow.rotation.y = Math.PI / 2;
  root.add(glow);

  const scene = new Scene();
  scene.add(root);
  const camera = new PerspectiveCamera(file.camera.fov, 16 / 9, 0.05, 60);
  const path = spline(
    file.camera.keys.map((key) => ({ at: key.at, value: [...key.eye, ...key.look] })),
  );
  const spot = [0, 0, 0, 0, 0, 0];
  const upright = new Matrix4();
  const flipped = new Matrix4().makeScale(1, -1, 1);
  root.matrixAutoUpdate = false;

  function pose(progress: number) {
    path(progress, spot);
    camera.position.set(spot[0]!, spot[1]!, spot[2]!);
    camera.lookAt(spot[3]!, spot[4]!, spot[5]!);
    camera.updateMatrixWorld();
  }

  function orient(matrix: Matrix4, mirrored: number) {
    root.matrix.copy(matrix);
    root.matrixWorldNeedsUpdate = true;
    shared.mirrored.value = mirrored;
  }

  function render(progress: number) {
    pose(progress);
    for (const floor of floors) floor.visible = false;
    orient(flipped, -1);
    renderer.setRenderTarget(mirror);
    renderer.render(scene, camera);
    for (const floor of floors) floor.visible = true;
    orient(upright, 1);
    renderer.setRenderTarget(null);
    renderer.render(scene, camera);
  }

  async function warmUp() {
    const meshes = [...root.children];
    for (const mesh of meshes) mesh.visible = false;
    for (let index = 0; index < meshes.length; index += warmUpStep) {
      const batch = meshes.slice(index, index + warmUpStep);
      for (const mesh of batch) {
        mesh.visible = true;
        mesh.frustumCulled = false;
      }
      const grounds = floors.filter((floor) => batch.includes(floor));
      for (const floor of grounds) floor.visible = false;
      renderer.setRenderTarget(mirror);
      renderer.render(scene, camera);
      for (const floor of grounds) floor.visible = true;
      renderer.setRenderTarget(null);
      renderer.render(scene, camera);
      for (const mesh of batch) {
        mesh.visible = false;
        mesh.frustumCulled = true;
      }
      await pause();
      signal.throwIfAborted();
    }
    for (const mesh of meshes) mesh.visible = true;
  }

  function resize(width: number, height: number, ratio: number) {
    renderer.setPixelRatio(ratio);
    renderer.setSize(width, height, false);
    renderer.getDrawingBufferSize(shared.resolution.value);
    const share = coarse ? mirrorScale.coarse : mirrorScale.fine;
    mirror.setSize(
      Math.max(2, Math.round(shared.resolution.value.x * share)),
      Math.max(2, Math.round(shared.resolution.value.y * share)),
    );
    camera.aspect = width / height;
    camera.fov = verticalFov(camera.aspect, file.camera.fov);
    camera.updateProjectionMatrix();
  }

  function dispose() {
    for (const child of root.children) if (child instanceof Mesh) child.geometry.dispose();
    for (const material of materials) material.dispose();
    (glow.material as MeshBasicMaterial).dispose();
    for (const texture of textures.values()) {
      (texture.image as ImageBitmap).close();
      texture.dispose();
    }
    mirror.dispose();
    renderer.dispose();
    renderer.forceContextLoss();
  }

  try {
    for (const texture of textures.values()) {
      renderer.initTexture(texture);
      await pause();
      signal.throwIfAborted();
    }
    pose(0);
    for (const mesh of root.children) {
      renderer.compile(mesh, camera, scene);
      await breathe();
      signal.throwIfAborted();
    }
    await renderer.compileAsync(scene, camera);
    signal.throwIfAborted();
    await warmUp();
  } catch (error) {
    dispose();
    throw error;
  }
  return { render, resize, dispose };
}
