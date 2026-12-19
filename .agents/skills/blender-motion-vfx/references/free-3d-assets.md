# Free CC0 3D Asset MCPs, APIs & Style Keywords

## 1. Free 3D Asset MCP Servers
- **`codepawl/asset-gate` (All-in-One, 40,000+ CC0/CC-BY GLBs):**
  `{ "free-3d-assets": { "url": "https://assets.codepawl.com/mcp" } }`
- **`3D Valley MCP`:** Semantic search over 10,000+ CC0 models, PBR textures, and HDRIs filtered by triangle count & meter size.
- **`gregkop/sketchfab-mcp-server`:** Uses a free Sketchfab API token to fetch downloadable `.glb`/`.gltf` models.
- **`mcp-for-blender` built-in Poly Haven tools:** `search_polyhaven_assets`, `download_polyhaven_asset`, `set_texture`.

## 2. Direct Zero-Auth CC0 Sources
| Source | License | Best For | Access |
| :--- | :--- | :--- | :--- |
| **Poly Haven** | CC0 | HDRIs, 8K PBR textures, props | `https://api.polyhaven.com/assets` (`scripts/fetch_3d_assets.py`) |
| **ambientCG** | CC0 | 2,000+ PBR materials & HDRIs | `https://ambientcg.com/api/v2/full_json` (`scripts/fetch_3d_assets.py`) |
| **Kenney.nl** | CC0 | Low-poly & voxel/block kits | Direct `.zip` (GLB/FBX) on `/assets/category:3D` |
| **Quaternius** | CC0 | Stylized low-poly packs | Direct `.zip` (GLB/FBX) |
| **Poly Pizza** | CC0/CC-BY | Single-mesh low-poly props | Searchable `.glb` catalog |
| **3DTextures.me** | CC0 | Stylized PBR materials | Direct `.zip` links |

## 3. Style Keywords & `bpy` Import
- **Voxel:** `voxel`, `voxel-art`, `magica-voxel`, `blocky`, `pixel-art-3d`, `isometric-voxel`
- **Low-Poly:** `low-poly`, `flat-shaded`, `faceted`, `stylized`, `kenney`, `quaternius`
- **Photoreal / Diorama:** `photogrammetry`, `pbr`, `polyhaven`, `diorama`, `floating-island`, `modular-kit`
- **Technical filters:** `glb` / `gltf`, `cc0`, `under-10k-tris` (keeps EEVEE sub-second on 8 GB RTX 5060).
```python
import bpy
bpy.ops.import_scene.gltf(filepath=r"C:\Users\abini\Assets\hyperx-vault\3d-assets\asset.glb")
```
