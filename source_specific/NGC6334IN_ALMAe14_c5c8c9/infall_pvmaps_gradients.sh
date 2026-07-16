dir="../../../results/NGC_6334_I_N/c5c8c9/per_hot_core/ALMAe14in_pvmaps"
python -m line_little_helper.pvmap_fitter --outdir "${dir}" --rms 1 mJy/beam --nsigma 5 --xrange 0.0 1.0 arcsec "${dir}/NGC_6334_I_N_ALMAe14in_offset.CH3CN_K3.ra260.22848_dec-35.75167.PA46.fits" "${dir}/NGC_6334_I_N_ALMAe14in_offset.CH3OH_spw1.ra260.22848_dec-35.75167.PA46.fits"

