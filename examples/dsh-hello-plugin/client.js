window.__ModuleLoader__.load({
  id: '@local/dsh-hello-plugin',
  factory(require) {
    const React = require('react')
    const h = React.createElement

    function HelloDshBadge() {
      return h(
        'div',
        {
          title: 'Hello DSH',
          style: {
            display: 'inline-flex',
            alignItems: 'center',
            gap: 6,
            padding: '4px 8px',
            borderRadius: 999,
            background: '#1f6feb',
            color: '#fff',
            fontSize: 12,
            lineHeight: 1.2,
            pointerEvents: 'none',
            userSelect: 'none',
          },
        },
        h('span', {
          style: {
            width: 7,
            height: 7,
            borderRadius: '50%',
            background: '#7ee787',
            display: 'inline-block',
          },
        }),
        'Hello DSH',
      )
    }

    return {
      inject: ['slots'],
      apply(ctx) {
        ctx.slots.inject('conversation.composer.dock', () =>
          ctx.slots.register(
            {
              name: 'conversation.composer.dock',
              id: 'dsh-hello-plugin',
              order: 5,
            },
            HelloDshBadge,
          ),
        )
      },
    }
  },
})
