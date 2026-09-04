"""Plot example spectra for paper."""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

results = Path(('../../../results/NGC_6334_I_N/c5c8c9/'
                'per_hot_core/extracted_spectra'))
figures = Path('../../../figures/NGC6334IN')
files = [('ALMAe9',
          'ALMAe9_CH3OH_cold_observed.tsv',
          'ALMAe9_CH3OH_cold_model.tsv'),
         ('ALMAe9 offset',
          'ALMAe9_offset_CH3OH_cold_observed.tsv',
          'ALMAe9_offset_CH3OH_cold_model.tsv')]
titles = (r'$17^h20^m54.8721^s$ $-35^d45^m06.427^s$',
          r'$17^h20^m54.8618^s$ $-35^d45^m06.166^s$')

#plt.style.use('paper')
fig, axs = plt.subplots(1, 2, figsize=(8,5))
for i, (ax, (label, obs, mod)) in enumerate(zip(axs, files)):
    obs_spec = np.loadtxt(results / obs)
    mod_spec = np.loadtxt(results / mod)
    ax.plot(obs_spec[:,0], obs_spec[:,1], ds='steps-mid', ls='-', color='k',
            label='Observed')
    ax.plot(mod_spec[:,0], mod_spec[:,1], ls='-', color='b', label='Model')
    if i==0:
        ax.set_xlabel('Observed frequency (GHz)')
        ax.set_ylabel('Temperature (K)')
    else:
        ax.legend()
    ax.set_xlim(220.06, 220.10)
    ax.annotate(f"({chr(ord('a')+i)}) {label}", (0.05, 0.94),
                xytext=(0.05, 0.94),
                xycoords='axes fraction')
    ax.set_title(titles[i])
    ax.ticklabel_format(axis='x', style='plain', useOffset=False)

fig.savefig(figures / 'example_spectra.pdf')
fig.savefig(figures / 'example_spectra.png')
    
