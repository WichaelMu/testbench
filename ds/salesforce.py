import time
import requests
import jwt

import log_event_module as lem

import dscore as dsc

import tbench_salesforce_module as tsf

def salesforce_context (correlation_id):
    salesforce_connection = tsf.sf.setup_salesforce_connection (correlation_id)
    instance_url = salesforce_connection['instance_url']
    access_token = salesforce_connection['access_token']
    api_version = tsf.sf.get_latest_api_version (instance_url, access_token)

    return {
        'InstanceUrl': instance_url,
        'AccessToken': access_token,
        'ApiVersion': api_version
    }

def get_object_rows (sf_client, **kwargs):
    sf_result = tsf.get_salesforce_records (sf_client, **kwargs)
    sf_records = sf_result['records']

    print (sf_records)
    return sf_records

def get_object_fields (sf_client, object_api_name):
    sf_result = tsf.sf.get_salesforce_object_fields (sf_client, object_api_name)
    sf_fields = sf_result['fields']

    # print (sf_fields)
    return sf_fields

def get_limits (sf_context_object):
    limits = tsf.get_sf_limits (sf_context_object)
    print (limits)

def get_sf_object_count (sf_qobject, sf_context_object):
    sf_result = tsf.get_salesforce_records (
        sf_context_object,
        sf_qobject,
        fields = [ 'Id' ],
        fetch_all = True
    )

    record_count = sf_result['count']
    print (record_count)
    return record_count

def exec ():
    sf_context = salesforce_context ('')
    sf_client = tsf.sf.create_simple_salesforce_client (sf_context['InstanceUrl'], sf_context['AccessToken'], sf_context['ApiVersion'])
    qobject = 'Account'

    # get_sf_object_count (qobject, sf_context)
    # get_limits (sf_context)
    # return

    # r = tsf.delete_all_salesforce_records (sf_context, qobject)
    # print (r)
    # return

    # acc = tsf.get_qobject (sf_context, qobject)
    # print (tsf.normalise_ordered_dict (acc.describe ()))
    # return

    fields = get_object_fields (sf_client, qobject)

    # fields_to_grab = [ 'UTS_Identifier__c', 'PreferredName__pc' ]
    get_object_rows (
        sf_context,
        object_api_name = qobject,
        fields = fields,
        where_equals = {
            'UTS_Identifier__c': '25826280'
        },
        limit = 5
    )

if (__name__ == '__main__'):
    exec ()
