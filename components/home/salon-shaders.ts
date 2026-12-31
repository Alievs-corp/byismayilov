export const vertexShader = /* glsl */ `
#ifdef HAS_NORMAL
out vec3 vNormal;
#endif
#ifdef HAS_MAP
in vec2 tile;
uniform vec2 tileReach;
out vec2 vTile;
#endif
#ifdef LIGHT_MAP
in vec2 light;
out vec2 vLight;
#endif
#ifdef LIGHT_VERTEX
in vec3 colour;
out vec3 vLight;
#endif
out vec3 vWorld;

void main() {
  vec4 world = modelMatrix * vec4(position, 1.0);
  vWorld = world.xyz;
#ifdef HAS_NORMAL
  vNormal = normal * 2.0 - 1.0;
#endif
#ifdef HAS_MAP
  vTile = tile * tileReach;
#endif
#ifdef LIGHT_MAP
  vLight = light;
#endif
#ifdef LIGHT_VERTEX
  vLight = mix(colour / 12.92, pow((colour + 0.055) / 1.055, vec3(2.4)), step(0.04045, colour));
#endif
  gl_Position = projectionMatrix * viewMatrix * world;
}
`;

export const fragmentShader = /* glsl */ `
precision highp float;
uniform vec3 tint;
uniform float range;
uniform float mirrored;
#ifdef HAS_MAP
uniform sampler2D map;
in vec2 vTile;
#endif
#ifdef LIGHT_MAP
uniform sampler2D lightMap;
in vec2 vLight;
#endif
#ifdef LIGHT_VERTEX
in vec3 vLight;
#endif
#ifdef HAS_NORMAL
in vec3 vNormal;
#endif
#ifdef SHINE
uniform sampler2D envMap;
uniform float envLod;
#endif
#ifdef FLOOR
uniform sampler2D reflection;
uniform vec2 resolution;
#endif
#ifdef GLASS
uniform float opacity;
#endif
in vec3 vWorld;
out vec4 outColor;

vec3 encode(vec3 value) {
  return mix(value * 12.92, 1.055 * pow(max(value, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055, step(0.0031308, value));
}

vec3 decode(vec3 value) {
  return mix(value / 12.92, pow((value + 0.055) / 1.055, vec3(2.4)), step(0.04045, value));
}

float grain(vec2 point) {
  return fract(52.9829189 * fract(dot(point, vec2(0.06711056, 0.00583715))));
}

void main() {
  vec3 base = tint;
#ifdef HAS_MAP
  base *= texture(map, vTile).rgb;
#endif
  vec3 shaded = base;
#ifdef LIGHT_MAP
  shaded *= texture(lightMap, vLight).rgb * range;
#endif
#ifdef LIGHT_VERTEX
  shaded *= vLight * range;
#endif
#if defined(SHINE) || defined(FLOOR)
  vec3 view = normalize(vWorld - cameraPosition);
#endif
#ifdef SHINE
#ifdef HAS_NORMAL
  vec3 facing = normalize(vNormal);
  facing.y *= mirrored;
#else
  vec3 facing = normalize(cross(dFdx(vWorld), dFdy(vWorld)));
#endif
  facing = faceforward(facing, view, facing);
  vec3 way = reflect(view, facing);
  way.y *= mirrored;
  vec2 spot = vec2(atan(way.x, -way.z) * 0.15915494 + 0.5, asin(clamp(way.y, -1.0, 1.0)) * 0.31830989 + 0.5);
  vec3 room = textureLod(envMap, spot, envLod).rgb;
#ifdef METAL
  shaded = mix(shaded, room * mix(vec3(1.0), base * 1.7, METAL_TINT), SHINE);
#else
  float edge = 1.0 - max(dot(-view, facing), 0.0);
  shaded += room * SHINE * (0.3 + 0.7 * edge * edge * edge);
#endif
#endif
#ifdef FLOOR
  float slope = 1.0 - max(-view.y, 0.0);
  vec3 mirror = decode(textureLod(reflection, gl_FragCoord.xy / resolution, 1.0).rgb) * 0.5
    + decode(textureLod(reflection, gl_FragCoord.xy / resolution, 2.6).rgb) * 0.5;
  shaded = mix(shaded, mirror, FLOOR * (0.3 + 0.7 * slope * slope * slope));
#endif
  vec3 coded = encode(min(shaded, vec3(1.0))) + (grain(gl_FragCoord.xy) - 0.5) / 255.0;
#ifdef GLASS
  outColor = vec4(coded, opacity);
#else
  outColor = vec4(coded, 1.0);
#endif
}
`;
