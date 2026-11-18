"""Calculate physical properties from continuum."""
from pathlib import Path

from astropy.io import fits
from astropy.modeling import models
from astropy.wcs import WCS
from radio_beam import Beam
from regions import Regions
import astropy.constants as ct
import astropy.units as u
import numpy as np

# Constants
regions = Path('../../regions')
results = Path('../../../clean_contsub_robust1_big_mosaic/spectuner/CH3OH')
temp_maps = ['T_ex.fits', 'T_ex_masked_filtered.fits']
continuum = Path('../../../continuum/NGC6334_concat_cont_avg_hogbom_robust0.5.image.pbcor.fits')
kappa = 0.24 * u.cm**2 / u.g
Rdg = 0.01
mH = 1.008 * u.u
mu = 2.8
wav = 1.33 * u.mm
freq = 226.0511 * u.GHz

def thin_mass(fnu, temp, dist):
    # Calculate mass
    # Hot dust in high-mass disks (Yamamuro, Tanaka & Okuzumi 2025)
    bb = models.BlackBody(temperature=temp)
    mass = fnu * dist**2 / (Rdg * kappa * bb(wav))
    mass = mass.to(u.M_sun, equivalencies=u.dimensionless_angles())

    return mass

def col_den(fpeak, temp, beam):
    # Calculate peak column density
    bb = models.BlackBody(temperature=temp)
    colden = fpeak / (beam.sr * bb(wav) * Rdg * kappa * mu * mH)

    return colden.to(1/cm**2)

def opt_depth(fpeak, temp, beam):
    # Optical depth
    bb = models.BlackBody(temperature=temp)
    tau_peak = -np.log(1 - fpeak / (beam.sr * bb(wav)))
    tau_peak = tau_peak.to(1)

    return tau_peak

def corr_mass(fnu, fpeak, temp, beam, dist):
    # Calculate mass corected by dust opacity at peak
    tau_peak = opt_depth(fpeak, temp, beam)
    mass = thin_mass(fnu, temp, dist)
    bb = models.BlackBody(temperature=temp)

    mass_corr = tau_peak * mass * beam.sr * bb(wav) / fpeak
    mass_corr = mass_corr.to(u.M_sun)

    return mass_corr, mass, tau_peak

def surface_den(mass, radius):
    # Calculate surface density
    sigma = mass / (np.pi * radius**2)
    sigma = sigma.to(u.g / u.cm**2)

    return sigma

def toomre_q(mass, star_mass, radius, temp):
    # Calculate Toomre-Q
    total_mass = mass + star_mass
    speed_sound = np.sqrt(7 * ct.k_B * temp / (5 * mu * mH))
    omega = np.sqrt(ct.G * total_mass / radius**3)
    sigma = surface_den(mass, radius)
    # Toomre Q
    toomre_q = speed_sound * omega / (np.pi * ct.G * sigma)
    toomre_q = toomre_q.to(1)

    return toomre_q

sources = {
    'ALMAe9_c1': {
        'fpeak': 3.4 * u.mJy,
        'fnu': 18.9 * u.mJy,
        'maj': 83 * u.mas,
        'min': 62 * u.mas,
        'region': 'NGC6334IN_ALMAe9_fit_hogbom_component1.crtf',
    },
    'ALMAe9_c2': {
        'fpeak': 0.9 * u.mJy,
        'fnu': 93.0 * u.mJy,
        'maj': 253 * u.mas,
        'min': 397 * u.mas,
        'region': 'NGC6334IN_ALMAe9_fit_hogbom_component2.crtf',
    },
    'ALMAe14_c1': {
        'fpeak': 3.0 * u.mJy,
        'fnu': 5.8 * u.mJy,
        'maj': 44 * u.mas,
        'min': 41 * u.mas,
        'region': 'NGC6334IN_ALMAe14_fit_hogbom_component1.crtf',
    },
    'ALMAe14_c2': {
        'fpeak': 0.3 * u.mJy,
        'fnu': 15.3 * u.mJy,
        'maj': 239 * u.mas,
        'min': 186 * u.mas,
        'region': 'NGC6334IN_ALMAe14_fit_hogbom_component2.crtf',
    },
    'ALMAe39': {
        'fpeak': 1.3 * u.mJy,
        'fnu': 3.1 * u.mJy,
        'maj': 59 * u.mas,
        'min': 38 * u.mas,
        'region': 'NGC6334IN_ALMAe39_fit_hogbom.crtf',
    },
}

if __name__ == '__main__':
    distance = 1.35 * u.kpc
    # Continuum beam
    beam = Beam(major=0.0366206 * u.arcsec, minor=0.0253837 * u.arcsec,
                pa=54.6589 * u.deg)

    # Continuum map
    cont_map = fits.open(continuum)[0]
    bunit = u.Unit(cont_map.header['BUNIT'])
    wcs_cont = WCS(cont_map, naxis=2)

    for tmap in temp_maps:
        # Temperature map
        temp_map = fits.open(results / tmap)[0]
        unit = u.Unit(temp_map.header['BUNIT'])
        wcs = WCS(temp_map, naxis=2)
        print(f'Temperature map: {tmap}')

        for src, info in sources.items():
            # Read region
            print(f'Source: {src}')
            region = regions / info['region']
            reg = Regions.read(region, format='crtf')[0]
            pix_reg = reg.to_pixel(wcs)

            # Make mask
            mask = pix_reg.to_mask().to_image(temp_map.data.shape[-2:])
            masked_data = np.ma.array(temp_map.data, mask=~mask.astype(bool))
            masked_data = np.ma.masked_invalid(masked_data)

            # Brightness temperature
            pix_reg = reg.to_pixel(wcs_cont)
            mask = pix_reg.to_mask().to_image(cont_map.data.shape[-2:])
            masked_cont = np.ma.array(np.squeeze(cont_map.data),
                                      mask=~mask.astype(bool))
            fpeak = np.ma.max(masked_cont) * bunit
            tbr = fpeak.to(u.K, u.brightness_temperature(freq, beam))
            
            print('Using region mask:')
            mean_temp = np.ma.mean(masked_data) * unit
            median_temp = np.ma.median(masked_data) * unit
            print(f'Mean temperature: {mean_temp}')
            print(f'Median temperature: {median_temp}')
            mass_corr, mass, tau_peak = corr_mass(info['fnu'], info['fpeak'],
                                                  median_temp, beam, distance)
            print(f'Optically thin mass: {mass}')
            print(f'Corrected mass: {mass_corr}')
            print(f'Optical depth: {tau_peak}')
            mass_corr, mass, tau_peak = corr_mass(info['fnu'], fpeak * u.beam,
                                                  tbr, beam, distance)
            print('Using brightness temperature:')
            print(f'Brightness temperature: {tbr}')
            print(f'Optically thin mass: {mass}')
            print(f'Corrected mass: {mass_corr}')
            print(f'Optical depth: {tau_peak}')


            print('-' * 80)
        print('=' * 80)

