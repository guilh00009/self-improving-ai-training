# Project Overview

## System Architecture

Self-improving AI training system with continuous browser learning capabilities.

### Core Components

1. **Data Acquisition Pipeline**
   - Web scraper with robots.txt compliance
   - Synthetic UI dataset generation
   - Knowledge integration

2. **Training Loop**
   - 4-phase orchestration
   - Phase 1: UI Training
   - Phase 2: Evaluation
   - Phase 3: Browser Learning
   - Phase 4: Knowledge Consolidation

3. **Browser Integration**
   - Playwright headless automation
   - UI-TARS grounding model
   - Safety constraints

4. **Model Management**
   - LoRA fine-tuning
   - Checkpoint versioning
   - Multi-model support

5. **Validation & Monitoring**
   - Jinja2 format preservation
   - TensorBoard integration
   - WandB tracking

## Data Flow