import orjson
import yaml

from functional import seq

import manifest_engine as engine
import py_log_event_module as lem

import dscore as dsc

def load_event ():
    return dsc.load_json ('inputs/salesforce/null3.json')

def open_yaml (manifest_file_path):
    with open (manifest_file_path) as manifest:
          return yaml.safe_load (manifest)

    return ''

def dynamik_get (payload, in_array):
    t = payload
    for k in in_array:

        if (isinstance (t, dict)):
            t = t.get (k, {})

        elif (isinstance (t, list)):
            t = seq (t) \
                .filter (lambda x: k in x.keys ()) \
                .flat_map (lambda x: x[k] if isinstance (x[k], list) else [ x[k] ]) \
                .to_list ()

    return t

MANIFEST_STATIC_FIRE = {}

def get_cardcounting_identifiers (payload):
    kafka_key   = (dynamik_get (payload, MANIFEST_STATIC_FIRE['KAFKA_KEY'][0]), dynamik_get (payload, MANIFEST_STATIC_FIRE['KAFKA_KEY'][1]))
    student_id  = dynamik_get (payload,  MANIFEST_STATIC_FIRE['STUDENT_ID'])
    sequence_no = dynamik_get (payload,  MANIFEST_STATIC_FIRE['SEQ_NU'])

    print ([ kafka_key, student_id, sequence_no ])

def main ():
    start_time, correlation_id = lem.init_logger ('manifest-salesforce-engine')

    lem_data = {
        'started_at': start_time,
        'correlation_id': correlation_id
    }

    manifest = open_yaml ('inputs/salesforce/manifest-s-conn.yaml')

    global MANIFEST_STATIC_FIRE
    MANIFEST_STATIC_FIRE = engine.run_mapping (lem_data, {}, manifest, {})

    source = {
        'source': {
            'input': load_event (),
            'meta': {
                'kafka_key': lem.generate_ulid_now (),
                'kafka_topic': 'the-kafka-topic',
            }
        }
    }

    context = engine.evaluate_mapping_context (lem_data, manifest, source)

    transformed = engine.run_mapping (lem_data, context, manifest, source)
    get_cardcounting_identifiers (dynamik_get (source, [ 'source', 'input' ]))
    # print (transformed)

    return transformed

if (__name__ == '__main__'):
    main ()
