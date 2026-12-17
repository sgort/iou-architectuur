---
component: CPSV Editor
---

# Vendor Tab Implementation

---

## Architecture

```
VendorTab.jsx
  ├── Vendor dropdown (SPARQL → TriplyDB)
  ├── IKnowMappingTab.jsx  (conditional on vendor = iKnow URI)
  └── {VendorSpecificForm} (conditional on selected vendor URI)
        e.g. BlueriqVendorForm (inline in VendorTab for now)

src/utils/
  ├── triplydbHelper.js    # fetchReadTarget() — where the backend reads from
  ├── ronlHelper.js        # fetchAllRonlConcepts() — loads vendor dropdown
  ├── iknowParser.js       # iKnow XML parser
  └── ttlGenerator.js      # generateVendorServiceSection()
```

---

## Vendor list source

Vendors are the RONL method concepts, loaded from TriplyDB via SPARQL when the editor
mounts (`useEditorState.js`) and shared with the Legal tab, which shows the analysis
concepts from the same load. `fetchRonlConcepts()` sends this query, once for
`ronl:AnalysisConcept` and once for `ronl:MethodConcept`:

```sparql
PREFIX ronl: <https://regels.overheid.nl/termen/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT ?narrower ?prefLabel
WHERE {
  ronl:MethodConcept skos:narrower ?narrower .
  ?narrower skos:prefLabel ?prefLabel .
  FILTER(LANG(?prefLabel) = "nl" || LANG(?prefLabel) = "")
}
ORDER BY ?prefLabel
```

Endpoint: none is written into the editor (since v2026.12.2). It first asks the backend
for its read target, `GET /v1/triplydb/read-target`, and sends the query, through the
backend's `POST /v1/triplydb/query` proxy, to the RONL endpoint that answer names
(`endpoints.ronl`). The vendors therefore come from whichever TriplyDB the backend is
configured for, the same instance the editor publishes to. When the backend has no
TriplyDB configured, does not answer within 5 seconds or gives an incomplete answer, no
query is made and the tab says *The backend has no TriplyDB configured, so vendors cannot
be loaded.* A failing query shows *Failed to load vendors from TriplyDB. Please check your
connection.*

Vendor URIs follow the pattern `https://regels.overheid.nl/termen/{VendorName}`.

---

## Vendor state shape

```javascript
vendorService: {
  selectedVendor: string,         // Vendor URI
  serviceTitle: string,
  contact: {
    contactPerson: string,
    email: string,
    phone: string,
    website: string,
    logo: string,                 // PNG data URL, scaled to fit 512 px (utils/logoImage.js); '' when none
  },
  technical: {
    serviceUrl: string,
    license: string,
    accessType: string,
  },
  serviceNotes: string,
  certification: {
    status: string,               // 'not-certified' | 'self-assessed' | 'certified'
    certifiedBy: string,          // Organisation URI
    certifiedAt: string,          // ISO date
    certificationNote: string,
  }
}
```

`contact.logo` is set by `handleVendorLogoUpload` in `VendorTab.jsx`, which calls
`readScaledImage(file)` from `src/utils/logoImage.js`. That reads the file, draws it on a
canvas scaled by `fitWithin` to at most `VENDOR_LOGO_MAX_SIDE` (512) px on its longer side,
proportions kept, and resolves with `canvas.toDataURL('image/png')`. No file size is checked;
the hint under the button reads *PNG, JPG or SVG; stored as a PNG of at most 512 px*. It
rejects a file that cannot be read or decoded, and an image that decodes with a width or
height of 0 — as an SVG with only a `viewBox` can — with *The image has no size. For an SVG,
add width and height attributes to its `<svg>` element*: drawn anyway, that was an empty
canvas whose `"data:,"` was stored and published as the logo (ttl-editor#282). The tab shows
a rejection as *Could not use this logo:* followed by the reason.

---

## TTL output

The generated Turtle for a vendor service:

```turtle
<https://regels.overheid.nl/vendor-services/{vendor}/{serviceId}>
    a ronl:VendorService ;
    dct:title "{serviceTitle}"@nl ;
    ronl:basedOn <https://regels.overheid.nl/services/{serviceId}> ;
    ronl:implementedBy <{vendorUri}> ;
    schema:provider [
        a schema:Organization ;
        schema:name "{vendorName}" ;
        schema:image <./assets/{VendorName}_vendor_logo.png> ;
        schema:contactPoint [
            schema:name "{contactPerson}" ;
            schema:email "{email}" ;
            schema:telephone "{phone}"
        ] ;
        foaf:homepage <{website}>
    ] ;
    schema:url <{serviceUrl}> ;
    schema:license "{license}" ;
    ronl:certificationStatus "{status}"^^xsd:string ;
    ronl:certifiedBy <{certifiedByUri}> ;
    ronl:certifiedAt "{date}"^^xsd:date .
```

---

## Adding a new vendor integration

1. Create `src/components/tabs/vendors/{VendorName}VendorForm.jsx` with the vendor-specific form fields.
2. Add conditional rendering in `VendorTab.jsx`:

```javascript
{selectedVendor === 'https://regels.overheid.nl/termen/YourVendor' && (
  <YourVendorForm vendorService={vendorService} setVendorService={setVendorService} />
)}
```

3. Implement a data parser in `src/utils/{vendorName}Parser.js` if the vendor provides an importable data format.
4. Add state management for any vendor-specific configuration fields.
5. Add the vendor's URI to the RONL vocabulary in TriplyDB so it appears in the dropdown.

---

## Certification auto-population

The Vendor tab watches the Organisation tab's identifier and automatically populates `vendorService.certification.certifiedBy` with the competent authority URI:

```javascript
useEffect(() => {
  if (organization.identifier) {
    const orgUri = organization.identifier.startsWith('http')
      ? organization.identifier
      : `https://regels.overheid.nl/organizations/${organization.identifier}`;
    setVendorService(prev => ({
      ...prev,
      certification: { ...prev.certification, certifiedBy: orgUri }
    }));
  }
}, [organization.identifier]);
```

---

## Planned enhancements

- **v1.9.1** — Import support: parse `ronl:VendorService` entities from imported Turtle files, enabling full round-trip for vendor metadata.
- **v1.10.0** — Additional vendor form components (Oracle Policy Automation, IBM ODM).
- **v2.1.0** — Public certification registry: SPARQL query across all `ronl:VendorService` instances with certified status, displayed as a searchable table.
