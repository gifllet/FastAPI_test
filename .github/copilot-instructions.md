# Copilot Instructions for FastAPI Image Gallery

## Overview
Single-route FastAPI app serving an interactive image gallery with folder-based organization. Images are served from `static/gallery/<folder>/` and browsable via modal viewer with keyboard/mouse navigation.

## Quick Start (Dev)
```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\activate
pip install fastapi uvicorn jinja2 python-multipart
uvicorn main:app --reload  # http://localhost:8000
```

## Architecture

### Backend (`main.py`)
- **Route**: `GET /` - renders `index.html` with gallery context
- **Query param**: `folder` (default: `"current"`) - selects which subfolder to display
- **Base path**: `BASE_DIR = "static/gallery"` - all album folders stored here
- **Fallback logic**: Invalid folder requests redirect to `DEFAULT_FOLDER`
- **Image filter**: Case-insensitive match on `.png`, `.jpg`, `.jpeg`, `.gif`; sorted alphabetically
- **Subfolder discovery**: `get_top_level_subfolders()` lists immediate subdirs only (not recursive)

**Template context passed to `index.html`**:
- `request` - FastAPI request object (required by Jinja2)
- `images` - sorted list of image filenames in current folder
- `subfolders` - sorted list of top-level album folder names
- `current_folder` - active folder name (used in paths and UI)

### Frontend (`templates/index.html`)
Single template implementing:
1. **Folder switcher** - `<select>` dropdown + button that navigates to `/?folder=<name>`
2. **Thumbnail grid** - `display: flex; flex-wrap: wrap` layout with 150px previews
3. **Modal viewer** - Fullscreen image with:
   - **Navigation**: Arrow buttons (previous/next, wraps cyclically), keyboard arrows + Escape
   - **File caption**: Displays filename in top-left
   - **Image path**: `/static/gallery/{{ current_folder }}/{{ filename }}`

**Client-side data**: `const images = {{ images | tojson }};` - array injected server-side, used for modal index tracking

**Key CSS classes** (nested in `<style>`):
- `.gallery` - flex container for thumbnails
- `.modal` - fixed fullscreen overlay (display: none by default; flex when active)
- `.nav-btn.prev` / `.nav-btn.next` - positioned buttons
- `.close` - top-right X button

### Static Assets (`static/`)
- `style.css` - Not actively used (styles embedded in index.html)
- `gallery/` - Album folders; auto-discovered by backend
  - `current/` - Default folder (hardcoded as DEFAULT_FOLDER)
  - `folder1/`, `folder2/`, ... - Custom albums (images auto-populated on folder add)

### Unused Template (`templates/detail.html`)
References `/static/images/{{ filename }}` (differs from active path `/static/gallery/...`). **Status**: Appears outdated; not wired to any route.

## Patterns & Conventions

### Adding a New Album
```bash
mkdir static/gallery/my_album
# Copy/add *.jpg, *.png files to my_album/
# No code changes needed; next reload shows in dropdown
```

### Frontend Data Flow
1. Backend renders `index.html`, serializes `images` array to JSON
2. Client JavaScript stores array in `const images` for modal index lookups
3. Modal path reconstructed: `/static/gallery/{{ current_folder }}/images[currentIndex]`
4. Folder change: Submit `<select>` → navigate to `/?folder=<new>` → reload page

### Key Implementation Details
- **Sorting**: Applied at backend (`sorted()` for folders & images). Preserve when modifying list logic.
- **Modal state**: Stored in `currentIndex` variable; updated by prev/next; wraps modulo arithmetic
- **Keyboard handlers**: Only active when `modal.style.display === "flex"` (prevents key conflicts when modal closed)
- **Escaping**: Use `{{ | tojson }}` Jinja filter to safely serialize Python lists to JSON in `<script>`

## Important Caveats
- **Path mismatch**: `index.html` uses `/static/gallery/{{ current_folder }}/...` but `detail.html` references `/static/images/...` - no route serves detail.html or `/static/images`
- **No fallback folder listing**: If `folder` param is invalid, user is silently redirected to `DEFAULT_FOLDER` instead of showing error
- **Case sensitivity**: Image filenames are case-sensitive in URLs but filtering is case-insensitive
- **No pagination**: All images in a folder load as thumbnails; no lazy loading or pagination

## Testing / Verification
1. Add test folder: `mkdir static/gallery/test` → place test images
2. Reload dev server (uvicorn watches for folder creation)
3. Visit `http://localhost:8000/?folder=test`
4. Verify images appear in grid and modal works (click thumbnail, arrow keys, Escape)

## Future Considerations
- `detail.html` is unreachable; decide whether to wire a dedicated detail route or remove
- Consider adding image count / folder info in UI
- No backend validation of folder names (e.g., path traversal via `?folder=../other_folder`)
- CSS in static/style.css is unused; consolidate into templates or remove