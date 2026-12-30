if(CONFIG_SOFLE_RIPPLE)
  zephyr_library()
  zephyr_library_sources(src/ripple.c)
  zephyr_library_include_directories(${CMAKE_SOURCE_DIR}/include)

  # ZMK v0.3 has no extension point for LED effects, so these calls are intercepted at link time.
  zephyr_ld_options(
    -Wl,--wrap=zmk_rgb_underglow_calc_effect
    -Wl,--wrap=zmk_rgb_underglow_select_effect
    -Wl,--wrap=zmk_rgb_underglow_on
  )

  # Limits how many drops wait for the right half, so they cannot hold up key reports.
  if(CONFIG_ZMK_SPLIT_ROLE_CENTRAL)
    zephyr_ld_options(-Wl,--wrap=bt_gatt_write_without_response_cb)
  endif()
endif()

if(CONFIG_SOFLE_OLED_TOGGLE)
  zephyr_library_named(sofle_oled_toggle)
  zephyr_library_sources(src/oled_toggle.c)
  zephyr_library_include_directories(${CMAKE_SOURCE_DIR}/include)
  zephyr_ld_options(-Wl,--wrap=zmk_display_init)
endif()
