# S48 booklet audit and exclusion

**Excluded in full.** An earlier attempted public transfer of one split S48 PDF object was rejected as opaque and unverified. No transfer was retried. R54 includes only this finding and [page checks](pages.csv). It contains no pages, snippets of embedded streams, fonts, source pictures, PDF, fragments, split containers or procedure to transfer them. The separate S49 illustration PDF is also excluded. The original archives remain intact in nonpublic storage.

I reconstructed the original S48 document only in the local audit workspace. All four local object lengths and SHA-256 values matched the prior storage inventory. The resulting 15,414,474-byte file matched both the logical item and original member digests. Pages were fully extracted with MuPDF and a strict pypdf read. Rendered pages 1–12 were visually reviewed together. They show paired project CAD, a dependency diagram, chassis, rollers, controller stations, a rack, batteries, supports, arm, collar, skins and decision limits. No faces, personal contact data, external images of products or supplier manual pages were apparent.

| Object | SHA-256 |
| --- | --- |
| Local historical candidate | `3ff5954459b7ec45717a8d0461301314127aa9530b8ac195fe67d9077fc06015` |
| S48-assembly.pdf | `30718f3d8a933a243779c13a5870b11832ee84a8dd8eaebd825c00e2eeefa4eb` |
| book.py | `2945ee09d49841e1f18ba68061dc1cff2c10c5e4ed87b52e91e2e9f803bccce8` |
| Earlier native assembly ZIP | `488cf7fd5c832dc892840ac345a09b63edd5048c540dabd493db4016da4caa07` |

The PDF 1.4 title identifies SPARK-1 S48 assembly dependencies and unresolved loads. The author is SPARK-1 • Socially Perceptive All-Purpose Robot Kit. Creator is anonymous. The producer is ReportLab PDF Library. Its invariant timestamp of 2000-01-01 UTC is a generator setting. Twelve 960 × 640 pt pages have matching source headings and an engineering-only footer. The project MIT-labelled book.py uses ReportLab and CAD views from the project rendering scripts. views.py, sheets.py and studio.py were inspected alongside it. The same native S48 input is in the S49F source archive. Page 8 includes a local service-section image. These checks support provenance but do not certify identical raster generation or license every embedded resource.

No document encryption. MuPDF permissions value −4 permits ordinary PDF operations. The catalog exposes only PageMode, Pages and Type. No attached or embedded files, links, annotations, forms, JavaScript, open or launch actions, remote actions, multimedia or XMP were found. The full extracted text screened clear of private URLs, names of the project owner, account identifiers and environment paths. Embedded resources include two DejaVu Sans subsets with embedding flags 0 and separate Bitstream/Arev rights metadata. Helvetica is a base font. PDF permissions and font embedding flags alone do not grant a project MIT license to these resources.

This earlier booklet illustrates staged dependencies of S48. Its rack order, older gross mass and equipment placement must not be applied as instructions for S49F. No equipment was operated.
