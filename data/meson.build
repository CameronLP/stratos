# Install icon
icon_dir = get_option('datadir') / 'icons' / 'hicolor' / 'scalable' / 'apps'
install_data('icons/hicolor/scalable/apps/dev.cameron.Stratos.svg',
  install_dir: icon_dir
)

desktop_file = i18n.merge_file(
        input: 'dev.cameron.Stratos.desktop.in',
       output: 'dev.cameron.Stratos.desktop',
         type: 'desktop',
       po_dir: '../po',
      install: true,
  install_dir: get_option('datadir') / 'applications'
)

desktop_utils = find_program('desktop-file-validate', required: false)
if desktop_utils.found()
  test('Validate desktop file', desktop_utils, args: [desktop_file])
endif

appstream_file = i18n.merge_file(
        input: 'dev.cameron.Stratos.metainfo.xml.in',
       output: 'dev.cameron.Stratos.metainfo.xml',
       po_dir: '../po',
      install: true,
  install_dir: get_option('datadir') / 'metainfo'
)

appstream_util = find_program('appstream-util', required: false)
if appstream_util.found()
  test('Validate appstream file', appstream_util, args: ['validate-relax', appstream_file])
endif

install_data('dev.cameron.Stratos.gschema.xml',
  install_dir: get_option('datadir') / 'glib-2.0' / 'schemas'
)

compile_schemas = find_program('glib-compile-schemas', required: false)
if compile_schemas.found()
  test('Validate schema file',
    compile_schemas,
    args: ['--strict', '--dry-run', meson.current_source_dir()]
  )
endif
