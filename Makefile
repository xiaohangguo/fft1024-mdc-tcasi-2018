SHELL := /bin/bash
export FFT_ROOT := $(CURDIR)
.PHONY: test synth sta pnr check
test:
	bash sim/regress.sh
	python3 sim/audit.py
check:
	python3 sim/audit.py
synth:
	bash flow/syn.sh var uni
sta: test synth
	bash flow/mapped.sh
pnr: sta
	$(MAKE) -C "$(FLOW_HOME)" DESIGN_CONFIG="$(FFT_ROOT)/flow/config.mk" WORK_HOME="$(FFT_ROOT)/build/orfs" NUM_CORES=2 finish
