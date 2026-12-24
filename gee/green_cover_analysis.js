// Urban India 20: green cover (Dynamic World V1)
// PHASE 1: connection test only. The full green-cover analysis replaces this in Phase 2.
// Paste into https://code.earthengine.google.com and click Run.

var delhi = ee.Geometry.Point([77.209, 28.614]);

var images = ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1')
  .filterBounds(delhi)
  .filterDate('2025-01-01', '2026-01-01');

// Expected: a number greater than 0 in the Console tab.
print('Dynamic World images over central Delhi, 2025:', images.size());

Map.centerObject(delhi, 11);
