# AI Tooling and Usage Log

This document describes how AI tools were used during the design, implementation, review, and refinement of the Box Selection System. AI was used as a development assistant for brainstorming, architecture review, code generation, and documentation. All generated outputs were manually reviewed, refined, and verified before being included in the final solution.

---

# 1. AI Tooling Details

| Tool          | Purpose                                                                                                                  |
| ------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Antigravity   | Initial project planning, architecture generation, code scaffolding, implementation assistance, documentation generation |
| Google Gemini | Design review, architecture refinement, implementation improvements, code review, documentation improvements             |

**Role of AI**
* Backend architecture assistant
* Django development assistant
* Code reviewer
* Documentation assistant
* Test planning assistant

---

# 2. Prompts Used During Development

## Prompt 1 – Initial Assignment Planning and Requirements Analysis

**Prompt**
> Analyze the assignment for the AI-assisted Box Selection System. Summarize the requirements, identify assumptions, note any missing requirements, trace edge cases, and design the initial recommendation algorithm without writing any code. Wait for my approval before proceeding.

**Outcome**
Generated the Phase 1 requirement summary and proposed a 3D bin-packing heuristic simulation algorithm.

---

## Prompt 2 – Project Architecture and Scaffolding

**Prompt**
> Create the Django project folder layout and define the high-level architecture. Explain the separation of concerns between views, serializers, models, and services. Create an ASCII diagram mapping the request-response lifecycle.

**Outcome**
Generated the Phase 2 high-level architecture diagram and standard Django structure.

---

## Prompt 3 – Reviewing and Simplifying the Recommendation Algorithm

**Prompt**
> We need to simplify the box selection algorithm. Do not implement a 3D bin-packing algorithm or a First-Fit Decreasing heuristic. Assume that for an order of one or more products, a box is valid if:
> 1. Every product individually fits inside the box dimensions (allowing rotation).
> 2. The combined weight of all products is less than or equal to the box capacity.
> Update the recommendation algorithm design with these constraints, explain how rotations are handled via sorting, and include an O(B * P) complexity analysis.

**Outcome**
Refactored the recommendation algorithm design, replacing the 3D bin-packing simulation with the sorted-dimension check and weight validations.

---

## Prompt 4 – Models Design and Removing the Product Model

**Prompt**
> Propose the Django database models for the shipping system. The user has suggested that a Product database model is unnecessary because products are incoming order payload data and do not need to be persisted. Update the model design to keep only the Box model, remove the index on maximum_weight_capacity, add default ordering by cost, and add clear docstrings.

**Outcome**
Designed the Box model in `shipping/models.py` with SQL constraints, cost indexes, default ordering, and PEP-257 docstrings.

---

## Prompt 5 – Serializers Design and Refactoring

**Prompt**
> Design request and response serializers using Django REST Framework. Refactor the product list parsing to use a nested serializer pattern ProductInputSerializer(many=True) instead of ListField. Expose volume as a ReadOnlyField pointing to the model property, and format the output response to contain success, box, and message fields.

**Outcome**
Implemented the serializer layout in `shipping/serializers.py` with nested structures and response envelopes.

---

## Prompt 6 – Service Layer and Recommendation Helper Methods

**Prompt**
> Implement BoxSelectionService in shipping/services.py. Split the recommendation logic into small, focused private helper methods (e.g., normalizing product dimensions, calculating total weight, checking fits, and selecting candidates). Document the reliance on Box's default cost ordering, and add complexity annotations.

**Outcome**
Implemented the clean, modularized service class in `shipping/services.py`.

---

## Prompt 7 – API Views and Dynamic Response Refactoring

**Prompt**
> Create the view endpoint in shipping/views.py. Keep the view thin. Simplify the code by constructing the response dictionary once using the success status (recommended_box is not None) instead of maintaining two separate response structures. Document that the nested BoxSerializer is responsible for converting the Box instance.

**Outcome**
Implemented the thin `BoxRecommendationView` class in `shipping/views.py`.

---

## Prompt 8 – Testing Strategy

**Prompt**
> Write a comprehensive pytest-django suite. Include model check constraint validations, service-level rotational and capacity tests, API integration tests, and a specific view integration test checking that tie-breakers (cheapest cost, then smallest volume) are resolved correctly.

**Outcome**
Implemented the 25-item test suite across `tests/test_models.py`, `tests/test_services.py`, `tests/test_algorithm.py`, and `tests/test_views.py`.

---

## Prompt 9 – Documentation and Review

**Prompt**
> Generate the final README.md, AI_USAGE.md, and docs. In README.md, include a brief API reference summary. In TEST_OUTPUT.md, capture the actual pytest command execution output. In AI_USAGE.md, document the tools, actual prompts used, accepted/rejected/modified suggestions, and human review decisions.

**Outcome**
Generated project documentation templates and finalized markdown documents.

---

## Prompt 10 – Code Implementation and Scaffolding

**Prompt**
> Generate production-ready Django code file by file following the approved architecture. Wait for approval after each file before continuing.

**Outcome**
Generated and wrote Python code modules (models, admin, serializers, services, views, urls, and tests) step-by-step.

---

# 3. Accepted AI Suggestions

The following AI suggestions were accepted and implemented:
* **Django & DRF Scaffolding**: Utilized standard Django apps and DRF serializers.
* **Thin APIView Architecture**: Keeping API controllers focused on HTTP handling and routing.
* **Service Layer Separation**: Keeping the recommendation algorithm isolated from request contexts.
* **Response Serializer Design**: Wrapping box recommendations inside standardized envelopes.
* **pytest-django**: Using pytest with database transaction fixtures for testing.
* **Check Constraints**: Placing `CheckConstraint` validators inside Box model Meta configuration.
* **Volume computed property**: Exposing a calculated volume on the model class.
* **Documentation Structure**: Formatting files for README.md, docs/, and tests/.

---

# 4. Rejected AI Suggestions

Several AI recommendations were rejected during manual code review:
* **3D Bin Packing Algorithm**: Initially suggested to simulate spatial packing. Rejected as over-engineered, computationally expensive, and out of scope.
* **Product Database model**: Initial code persisted products. Rejected because products are short-lived order inputs rather than static warehouse configurations.
* **Weight Capacity Index**: Initially suggested a DB index on maximum weight capacity. Rejected because box types have very low cardinality (< 100 entries).

---

# 5. Modified AI Suggestions

The following suggestions were heavily modified during manual refinement:
* **Recommendation Algorithm**: Refactored from a packing simulation to a deterministic sorted-dimension comparison ($d_1 \le D_1 \text{ and } d_2 \le D_2 \text{ and } d_3 \le D_3$) and combined weight validation.
* **Serializer Nested Pattern**: Changed the product parser from `ListField` to nested `ProductInputSerializer(many=True, allow_empty=False)`.
* **ReadOnlyField for Volume**: Changed volume serialization from a standard `DecimalField` declaration to a `ReadOnlyField` pointing to the model property.
* **Modularity in Service Layer**: Refactored the unified `recommend_box` calculation into separate private helper methods (`_normalize_product_dimensions`, `_calculate_total_weight`, `_box_fits_products`, `_select_best_candidate`).
* **Static Methods**: Changed algorithm helpers inside `BoxSelectionService` from `@classmethod` to `@staticmethod` where they do not access class state.
* **Concisely Formatted Views**: Simplified the view to dynamically build the response dictionary once inside the endpoint, avoiding redundant nested check logic.
* **Pruning DB Schema**: Omitted the Product database model and weight capacity index to align directly with scope guidelines.

---

# 6. Engineering Review Process

To ensure production-quality output, every phase of the development lifecycle was iteratively reviewed:
1. **Requirements Review**: Refined the box selection strategy to align with deterministic parameters.
2. **Database Design Review**: Evaluated database models to exclude redundant tables and indexes.
3. **API Contract Review**: Modified serializers to use robust nested serializers and standardized output envelopes.
4. **Service Modularity Review**: Refined business logic into focused private helpers.
5. **Quality Assurance**: Iterated on boundary test cases and automated view integration tests.

---

# 7. Verification Process

The complete verification workflow below was executed to validate the final solution:
* **Manual Code Review**: Inspected files for readability, docstrings, typing annotations, and PEP8 compliance.
* **Django System Checks**: Executed system checks (`python manage.py check`) verifying settings configurations.
* **Database Migrations**: Applied migrations (`python manage.py migrate`) cleanly.
* **Pytest Execution**: Executed the complete pytest suite successfully with all 25 test cases passing.
* **Manual API Testing**: Checked responses using sample cURL payloads for success, fallback, and validation failure scenarios.
* **Documentation Review**: Cross-referenced README instructions and design decisions.

---

# 8. Final Collaboration Summary

AI tools (Antigravity and Google Gemini) were utilized as collaborative engineering assistants for ideation, architecture planning, code generation, and review. However, all significant design decisions, final acceptance of generated code, code modularity refactorings, and final execution verifications remained under manual human control to ensure maintainability, cleanliness, and correctness.
