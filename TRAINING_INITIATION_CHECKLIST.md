# Pre-Deployment Verification Checklist

## Environment Setup
- [ ] Google Colab Pro subscription (optional but recommended for longer sessions)
- [ ] HuggingFace account created (free signup at https://huggingface.co)
- [ ] HuggingFace API token generated
  - Go to https://huggingface.co/settings/tokens
  - Create new token with "repo" permission
  - Copy token to safe location
- [ ] Google Drive account with 5GB+ free space
  - Check: Drive → Storage quota
  - Target: 5GB minimum free space

## GPU Verification
- [ ] Colab GPU type is T4 (not CPU-only instance)
  - Open Colab → Runtime → Change runtime type
  - Confirm "GPU" is selected
- [ ] T4 GPU has 16GB VRAM
  - Run: `nvidia-smi` in Colab cell
  - Should show: Tesla T4, ~16GB memory

## Project Files
- [ ] Project repository cloned to Google Drive
  - Path: `/content/drive/MyDrive/self_improving_ai/`
  - Contains:
    - [ ] `config/training_config_colab_t4.yaml`
    - [ ] `src/modules/model_management/lora_trainer.py`
    - [ ] `src/modules/data_acquisition/ui_dataset_generator.py`
    - [ ] `generate_dataset.py`

## Model Availability
- [ ] Samful 4B model accessible
  - Model ID: `Guilherme34/Samful`
  - Test: In Colab terminal, run `huggingface-cli info Guilherme34/Samful`
- [ ] UI-TARS reference model accessible (optional)
  - Model ID: `ByteDance-Seed/UI-TARS-1.5-7B`

## Dependencies
- [ ] Python 3.8+ available in Colab
- [ ] Required packages installable:
  - [ ] torch (PyTorch)
  - [ ] transformers
  - [ ] peft (LoRA)
  - [ ] pydantic
  - [ ] pyyaml
  - [ ] requests
  - [ ] beautifulsoup4
  - [ ] pillow

## Configuration
- [ ] training_config_colab_t4.yaml reviewed and understood:
  - [ ] `batch_size: 4` (safe for T4)
  - [ ] `gradient_accumulation_steps: 4` (effective batch = 16)
  - [ ] `max_interactions: 150` (total training iterations)
  - [ ] `use_fp16: true` (mixed precision enabled)
  - [ ] `learning_rate: 5e-4` (appropriate for LoRA)
  - [ ] `convergence_patience: 15` (early stopping threshold)

## Data
- [ ] Synthetic UI dataset generation script available
  - File: `src/modules/data_acquisition/ui_dataset_generator.py`
  - Generates: 180 examples (126 train, 27 val, 27 test)
- [ ] Sample dataset size acceptable for T4
  - Expected: ~50MB uncompressed
  - Requirement: <1GB total for all data

## Storage
- [ ] Google Drive storage checked
  - Minimum required: 5GB
  - Breakdown:
    - Model weights: ~2GB
    - Optimizer state: ~2GB
    - Checkpoints: ~1GB
- [ ] Colab runtime disk space available
  - Requirement: 5GB on instance
  - Auto-cleaned after disconnect

## Access & Permissions
- [ ] HuggingFace token properly configured
  - Store in Colab secrets if available
  - Or use getpass() for manual input
- [ ] Google Drive permissions granted
  - Colab can read/write to Drive
  - Test with: `drive.mount('/content/drive')`
- [ ] No API rate limits expected
  - HuggingFace: ~1000 requests/hour
  - Google Drive: No strict rate limits for personal use

## Network
- [ ] Internet connection stable
  - Test: `!ping -c 5 8.8.8.8`
  - Required: Uninterrupted 2-4 hour connection
- [ ] No VPN/proxy issues
  - Direct access to huggingface.co
  - Direct access to Google Drive
- [ ] Firewall allows Colab access
  - HuggingFace CDN whitelisted
  - CUDA downloads accessible

## Monitoring Setup
- [ ] (Optional) Weights & Biases account created
  - Benefits: Real-time monitoring, comparison
  - Signup: https://wandb.ai
  - Token stored securely
- [ ] TensorBoard setup verified
  - Colab has native TensorBoard integration
  - Just need to save logs to `/content/logs/`

## Pre-Run Validation
- [ ] Test run completed successfully
  - Run: `python local_training_validator.py`
  - Result: validation_report.json with all "PASS"
- [ ] Sample inference test passed
  - Model loads without error
  - Can perform forward pass on dummy input
- [ ] Checkpoint save/load tested
  - Can save to temporary directory
  - Can load weights from checkpoint

## Colab-Specific
- [ ] Notebook settings optimized:
  - Runtime → Disconnect on inactivity: 60 minutes
  - Runtime → Factory reset all runtimes (before starting)
- [ ] Autosave enabled:
  - Colab auto-saves, but keep backup
- [ ] Session timeout understood:
  - Free Colab: ~12 hours max per session
  - Pro Colab: ~24 hours max per session
  - Strategy: Save checkpoint every 50 iterations

## Fallback Plans
- [ ] Procedure if GPU disconnects:
  - Resume from last checkpoint
  - Restart runtime
  - Verify model loads correctly
- [ ] Procedure if OOM occurs:
  - Reduce batch_size to 2
  - Increase gradient_accumulation to 8
  - Clear cache with `torch.cuda.empty_cache()`
- [ ] Procedure if slow training:
  - Check GPU utilization
  - Reduce num_workers
  - Verify no CPU bottleneck

## Final Sign-Off
- [ ] All checkboxes above completed
- [ ] Estimated runtime: 2-4 hours understood
- [ ] Results will be saved to Drive
- [ ] Ready to start training

---

**If any checkbox is not completed, address it before starting training.**
**Do not proceed with unchecked items.**