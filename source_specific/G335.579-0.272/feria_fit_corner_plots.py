"""Plot corner plot from results."""
from pathlib import Path
from itertools import product

import corner
import emcee
import numpy as np
import matplotlib.pyplot as plt

LABELS = {
    'vsys': (r'$\Delta v_{\rm sys}$', 'km/s'),
    'mass': (r'$M_{c}$', r'$M_\odot$'),
    'rcb': (r'$R_{\rm cb}$', 'au'),
    'rin': (r'$R_{\rm in}$', 'au'),
    'incl': ('$i$', 'deg'),
    'rout': (r'$R_{\rm out}$', 'au'),
    'lw': (r'$\Delta$ v', 'km/s'),
    'pa': (r'PA$_{\rm mid}$', 'deg'),
    'dra': (r'$\Delta\alpha$', 'mas'),
    'ddec': (r'$\Delta\delta$', 'mas'),
    'ireflare': (r'$F_{IRE}$', 'deg'),
}
parameters = ['mass', 'rcb', 'incl', 'rout', 'lw', 'ireflare', 'pa', 'dra',
              'ddec']
sigfig = 2

results = Path('../../../results/feria_fit')
figures = Path('../../../figures/G335.579-0.272/papers')
region = 'G335.579-0.272' 
sources = ['ALMAe1', 'ALMAe4']
fits = ['ire_all', 'ire_pvrot', 'ire_pvrot_pvout',
        'ire+disk_all', 'ire+disk_pvrot', 'ire+disk_pvrot_pvout']

for source, fit in product(sources, fits):
    model = results / f'{region}_{source}_{fit}'
    preliminary = results / f'{region}_{source}_{fit}_preliminary'
    if preliminary.exists():
        model = preliminary
    print('Model:', model)

    filename = model / 'chain.h5'
    sampler = emcee.backends.HDFBackend(filename)
    tau = sampler.get_autocorr_time(tol=0)
    try:
        burnin = int(2 * np.max(tau))
        print('Burn:', burnin)
    except ValueError:
        burnin = 200
        print('WARN: Burn:', burnin)
    post = sampler.get_chain(discard=burnin, flat=True)

    plt.style.use('viridis')
    fig = plt.figure(figsize=(15, 15))
    labels = [LABELS[key] for key in parameters]
    fig = corner.corner(post,
                        fig=fig,
                        quantiles=[0.16, 0.5, 0.84],
                        color='teal',
                        show_titles=False, #title_fmt='.2g',
                        plot_density=True,
                        plot_datapoints=True,
                        data_kwargs={'alpha': 0.01,
                                     'color': 'darkorange'},
                        contour_kwargs={'colors': 'darkslategray'}
                        )
    axes = np.array(fig.axes).reshape((9, 9))
    for i in range(9):
        vals = np.percentile(post[:, i], (16,50,84))
        val = float(f'{vals[1]:.{sigfig}g}')
        lims = np.diff(vals)
        minus = float(f'{lims[0]:.{sigfig}g}')
        plus = float(f'{lims[1]:.{sigfig}g}')
        ax = axes[i, i]
        key = parameters[i]
        name, unit = LABELS[key]
        val = f'{val:g}' if np.absolute(val)>=10 else f'{val}'
        plus = f'{plus:g}' if plus>=10 else f'{plus}'
        minus = f'{minus:g}' if minus>=10 else f'{minus}'
        ax.set_title((f'{name}={val}$'
                      f'^{{+{plus}}}'
                      f'_{{-{minus}}}${unit}'),
                     fontsize=13)

    for yi in range(9):
        for xi in range(yi):
            ax = axes[yi, xi]
            if xi == 0:
                key = parameters[yi]
                name, unit = LABELS[key]
                ax.set_ylabel(f'{name} ({unit})', fontsize=13)
            if yi == 8:
                key = parameters[xi]
                name, unit = LABELS[key]
                ax.set_xlabel(f'{name} ({unit})', fontsize=13)

    figname = figures / f'{source}_{fit}_mcmc_corner.pdf'
    fig.align_labels()
    plt.savefig(figname, bbox_inches='tight')
    plt.close()

