scene.camera=cameras['Hero']
if args.glb:run('exchange')
if args.save:
    run('finish_controls')
    run('presentation')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'McLaren_Senna.blend'),compress=True)
if args.views:
    # A boolean mesh evaluation can cache the controller before all of its
    # properties exist. Rebind any such drivers once, before taking stills.
    car.update_tag()
    bpy.context.view_layer.update()
    def invalid_bindings():
        return [(ob,fc) for ob in bpy.data.objects if ob.animation_data
                for fc in ob.animation_data.drivers if not fc.driver.is_valid]
    pending=invalid_bindings()
    if pending:
        log('Refreshing',len(pending),'late-bound controls')
        for ob,fc in pending:
            fc.driver.expression=fc.driver.expression.rstrip()+' '
            ob.update_tag()
        bpy.context.view_layer.update()
        bad=invalid_bindings()
        if bad:raise RuntimeError('Invalid controller on '+bad[0][0].name)
    for view in args.views.split(','):
        render(view)

