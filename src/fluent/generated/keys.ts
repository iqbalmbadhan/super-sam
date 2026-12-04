import '@servicenow/sdk/global'

declare global {
    namespace Now {
        namespace Internal {
            interface Keys extends KeysRegistry {
                explicit: {
                    bom_json: {
                        table: 'sys_module'
                        id: '0cc8a31332a1408db532829c32331b04'
                    }
                    package_json: {
                        table: 'sys_module'
                        id: '2a0572001c8b429fb3ae069d5c7d1a74'
                    }
                }
            }
        }
    }
}
