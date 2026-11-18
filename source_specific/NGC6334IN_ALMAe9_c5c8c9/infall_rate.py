"""Calculate inflows properties."""
from pathlib import Path

import numpy as np
import astropy.units as u
from astropy.io import fits
from astropy.wcs import WCS
from radio_beam import Beam
from regions import Regions
from astropy.stats import sigma_clip

from physical_properties import thin_mass

regions = Path('../../regions')
continuum = Path('../../../continuum/NGC6334_concat_cont_avg_hogbom_robust0.5.image.pbcor.fits')
results = Path('../../../clean_contsub_robust1_big_mosaic/spectuner/CH3OH/')
colden_maps = ['N_tot.fits', 'N_tot_masked.fits', 'N_tot_masked_filtered.fits']
#sources = {'ALMAe9': 414.8337809 * u.km/u.s/u.pc}
sources = {'ALMAe9': 3.2 * u.km/u.s/u.arcsec,
           'ALMAe14': 3.4 * u.km/u.s/u.arcsec}
slits = {
    'NGC6334IN_ALMAe9in_slit_0.1x1.0.crtf': 'ALMAe9',
    'NGC6334IN_ALMAe9in_slit_0.15x1.0.crtf': 'ALMAe9',
    'NGC6334IN_ALMAe9in_slit_0.2x0.7_offset.crtf': 'ALMAe9',
    'NGC6334IN_ALMAe14in_slit_0.1x0.7.crtf': 'ALMAe14',
    'NGC6334IN_ALMAe14in_slit_0.15x1.0.crtf': 'ALMAe14',
    'NGC6334IN_ALMAe14in_slit_0.2x1.0.crtf': 'ALMAe14',
}
distance = 1.35 * u.kpc
abundances = np.array([1E5, 1E6])
mu = 2.8
mH = (1.008 * u.u).cgs
cont_beam = Beam(major=0.0366206 * u.arcsec, minor=0.0253837 * u.arcsec,
                 pa=54.6589 * u.deg)
thresh_per_beam = 3 * 41 * u.uJy

def get_stats(data, unit):
    total = np.ma.sum(data) * unit
    mean = np.ma.mean(data) * unit
    median = np.ma.median(data) * unit
    clipped_data = sigma_clip(np.log10(data),
                              cenfunc=np.ma.median,
                              stdfunc=np.ma.std,
                              masked=True,
                              maxiters=None)
    total_clipped = np.ma.sum(10**clipped_data) * unit
    std = np.ma.std(data)
    std_clip = np.ma.std(10**clipped_data)
    ndata = np.sum(~data.mask)
    ndata_clip = np.sum(~clipped_data.mask)
    err_total = np.sqrt(ndata) * std * unit
    err_clip = np.sqrt(ndata_clip) * std_clip * unit
    std = std * unit

    print(f'Total: {total:.3e} +/- {err_total:.1e}')
    print(f'Mean: {mean:.3e} +/- {std:.1e}')
    print(f'Median: {median:.3e}')
    print(f'Total clipped: {total_clipped:.3e} +/- {err_clip:.1e}')
    print(f'Data size: {data.size}')
    print((f'Total mask data: {np.sum(data.mask)}' 
           f' (valid data: {np.sum(~data.mask)})'))
    print((f'Total mask clipped: {np.sum(clipped_data.mask)}'
           f' (valid data: {np.sum(~clipped_data.mask)})'))

    return total, mean, median, total_clipped, err_total, std, err_clip

def mass_from_colden(estimates, pixarea, nmask, distance, abundance):
    total, mean, median, total_clipped, err_total, std, err_clip = estimates
    m1 = mu * mH * distance**2 * pixarea / u.sr * abundance * total
    m2 = mu * mH * distance**2 * pixarea / u.sr * abundance * mean * nmask
    m3 = mu * mH * distance**2 * pixarea / u.sr * abundance * median * nmask
    m4 = mu * mH * distance**2 * pixarea / u.sr * abundance * total_clipped
    m1_err = mu * mH * distance**2 * pixarea / u.sr * abundance * err_total
    m2_err = (mu * mH * distance**2 * pixarea / u.sr * abundance * std *
              np.sqrt(nmask))
    m4_err =  mu * mH * distance**2 * pixarea / u.sr * abundance * err_clip

    print('Mass estimates:')
    print(f'From total: ', m1.to(u.M_sun), '+/', m1_err.to(u.M_sun))
    print(f'From mean: ', m2.to(u.M_sun),  '+/-', m2_err.to(u.M_sun))
    print(f'From median: ', m3.to(u.M_sun))
    print(f'From clipped: ', m4.to(u.M_sun), '+/-', m4_err.to(u.M_sun))

    return m1, m2, m3, m4, m1_err, m2_err, m4_err

def infall_rate(masses, gradient, distance):
    m1, m2, m3, m4, m1_err, m2_err, m4_err = masses
    grad = gradient * u.arcsec / distance.to(u.pc).value / u.au
    #grad = gradient / (u.km/u.s)
    #grad = 1/((1/grad).to(u.pc, equivalencies=u.parallax())) * u.km/u.s
    #grad = gradient
    ir1 = grad * m1
    ir2 = grad * m2
    ir3 = grad * m3
    ir4 = grad * m4
    ir1_err = grad * m1_err
    ir2_err = grad * m2_err
    ir4_err = grad * m4_err

    print('Infall rates estimates:')
    print(f'From total: ', ir1.to(u.M_sun/u.yr), '+/-',
          ir1_err.to(u.M_sun/u.yr))
    print(f'From mean: ', ir2.to(u.M_sun/u.yr), '+/-', ir2_err.to(u.M_sun/u.yr))
    print(f'From median: ', ir3.to(u.M_sun/u.yr))
    print(f'From clipped: ', ir4.to(u.M_sun/u.yr), '+/-',
          ir4_err.to(u.M_sun/u.yr))

# Read continuum
cont_map = fits.open(continuum)[0]
wcs_cont = WCS(cont_map, naxis=2)
thresh_per_pix = thresh_per_beam / cont_beam.pixels_per_beam(wcs_cont)

for colden_map in colden_maps:
    print(f'Working with map: {colden_map}')
    img = fits.open(results / colden_map)[0]
    unit = u.Unit(img.header['BUNIT'])
    wcs = WCS(img, naxis=2)
    pixarea = wcs.proj_plane_pixel_area().to(u.sr)

    for slit, src in slits.items():
        # Load data
        print(f'Source: {src}')
        print(f'Slit: {slit}')
        gradient = sources[src]
        region = regions / slit
        reg = Regions.read(region, format='crtf')[0]
        pix_reg = reg.to_pixel(wcs)

        # Mask data
        mask = pix_reg.to_mask().to_image(img.data.shape[-2:])
        masked_data = np.ma.array(img.data, mask=~mask.astype(bool))
        masked_data = np.ma.masked_invalid(masked_data)

        # Mass from continuum
        total_flux = np.sum(~masked_data.mask) * thresh_per_pix
        cont_mass = thin_mass(total_flux, 120*u.K, distance)
        print(f'Continuum mass: {cont_mass}')
        
        print('Using region mask:')
        estimates = get_stats(masked_data, unit)
        masses = mass_from_colden(estimates,
                                  pixarea,
                                  np.sum(mask),
                                  distance,
                                  abundances)
        infall_rate(masses, gradient, distance)

        print('-' * 80)
    print('=' * 80)

